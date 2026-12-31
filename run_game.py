"""run_game.py: plays the next 1,000 years with Claude. The rules live in game.py.

    python run_game.py --model sonnet --name claude-sonnet    the real game, saved in runs/claude-sonnet/
    python run_game.py --model sonnet --rehearsal             two practice rounds, saved in trials/. They never count
    python run_game.py --ai opus                              let another model play the AI
    python run_game.py --seed 7 --name other-luck             the same start with other droughts, diseases and eruptions

Run the same command again to carry on a stopped game from the same moment.
runs/<name>/story.txt grows while the game is played, so you can read along.
Exit codes: 0 finished, 2 a call kept failing, 3 usage limit, 4 call limit reached, 5 not signed in.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from game import AI, HOW, Game, billions, tell

HERE = Path(__file__).resolve().parent
CALL_TIMEOUT = 600  # seconds
WAITS = (5, 30)  # seconds before the second and the third try
EXIT = {"failed": 2, "usage limit": 3, "call limit": 4, "not signed in": 5}
COLOURS = {"NORTH": 94, "COAST": 93, "SOUTH": 92, "THE": 96}


class Stop(Exception):
    def __init__(self, why, detail=""):
        super().__init__(f"{why}: {detail}")
        self.why = why


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def clean(text):
    """Take folder paths, the user name, session IDs, emails and keys out of an error message."""
    text = re.sub(r"[A-Za-z]:[\\/][^\s\"']+|/(?:home|Users)/[^\s\"']+", "<path>", str(text))
    text = re.sub(r"[0-9a-f]{8}-[0-9a-f-]{27}", "<id>", text)
    text = re.sub(r"\b(?:sk-|session_|req_|msg_)[\w-]+", "<id>", text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<email>", text)
    user = os.environ.get("USERNAME") or os.environ.get("USER")
    return (text.replace(user, "<user>") if user else text)[:600]


def rules():
    """A fingerprint of the rules, so that everybody can see that two games were played by the same ones."""
    return hashlib.sha256((HERE / "game.py").read_text(encoding="utf-8").encode()).hexdigest()[:12]


def ask_claude(model, schema, briefing, report):
    """One claude -p call. Returns (answer or None, facts for the log). Only the listed facts are kept."""
    exe = shutil.which("claude")
    if not exe:
        raise Stop("failed", "the claude command was not found")
    started, clock = now(), time.monotonic()
    facts = {"started": started, "model_asked_for": model}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        briefing_file, empty = Path(folder) / "briefing.txt", Path(folder) / "empty"
        briefing_file.write_text(briefing, encoding="utf-8", newline="\n")
        empty.mkdir()  # players start in an empty folder, with no tools
        args = [exe, "-p", "--safe-mode", "--tools", "", "--model", model, "--output-format", "json",
                "--json-schema", json.dumps(schema), "--system-prompt-file", str(briefing_file), "--no-session-persistence"]
        try:
            done = subprocess.run(args, input=report, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", cwd=empty, timeout=CALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            return None, {**facts, "measured_ms": round((time.monotonic() - clock) * 1000), "error": "timed out"}
    facts["measured_ms"] = round((time.monotonic() - clock) * 1000)
    try:
        out = json.loads(done.stdout)
        assert isinstance(out, dict)
    except (json.JSONDecodeError, AssertionError):
        return None, {**facts, "error": clean(done.stderr or done.stdout or f"exit code {done.returncode}")}
    facts.update(models_used=sorted(out.get("modelUsage") or {}), duration_ms=out.get("duration_ms"),
                 usage=out.get("usage"), estimated_cost_usd_at_api_prices=out.get("total_cost_usd"))
    answer = out.get("structured_output")
    if out.get("is_error") or not isinstance(answer, dict) or any(k not in answer for k in schema["required"]):
        return None, {**facts, "error": clean(out.get("result") or out.get("errors") or out.get("subtype") or "no structured_output")}
    return answer, facts


def why_failed(error):
    text = error.lower()
    if re.search(r"not logged in|/login|authenticat|signed in|invalid api key|oauth", text):
        return "not signed in"
    if re.search(r"hit your .*limit|limit reached|limit.*resets|usage limit|out of usage", text):
        return "usage limit"
    return "failed"


def records(log_file):
    """The lines of a log. Only a real line break ends a line, whatever else the players write."""
    return [x for x in log_file.read_text(encoding="utf-8").split("\n") if x]


class Runner:
    """Keeps state.json (to carry on), log.jsonl (the full record) and story.txt (to read along) in one folder."""

    def __init__(self, folder, model, ai, seed=1, rounds=None, max_calls=0, at_once=4):
        self.folder, self.model, self.ai, self.rounds, self.max_calls, self.at_once = folder, model, ai, rounds, max_calls, at_once
        self.log_file, self.state_file, self.story_file = folder / "log.jsonl", folder / "state.json", folder / "story.txt"
        self.lock, self.rules = threading.Lock(), rules()
        folder.mkdir(parents=True, exist_ok=True)
        if self.state_file.exists():
            state = json.loads(self.state_file.read_text(encoding="utf-8"))
            if (state["model"], state["ai"], state["game"]["seed"]) != (model, ai, seed):
                sys.exit(f"{folder.name} was started with --model {state['model']} --ai {state['ai']} --seed {state['game']['seed']}. Use another --name.")
            if state.get("rules") != rules() and state["game"]["phase"] != "over":
                sys.exit(f"{folder.name} was started with other rules, so it can't go on with these. Move that folder away or use another --name.")
            self.game, self.calls, self.lines, self.told = Game.load(state["game"]), state["calls"], state["log_lines"], state["events_told"]
            # if the program died between writing the log and the state, drop the half-recorded step
            kept = records(self.log_file)
            if len(kept) != self.lines:
                self.log_file.write_text("".join(x + "\n" for x in kept[:self.lines]), encoding="utf-8", newline="\n")
            if not self.finished():
                self.write("resumed", calls=self.calls)
        else:
            self.game, self.calls, self.lines, self.told = Game(seed=seed), 0, 0, 0
            self.log_file.write_text("", encoding="utf-8")
            self.story_file.write_text("", encoding="utf-8")
            self.write("game_created", model=model, ai=ai, seed=seed, rules=rules())
        self.save()

    def finished(self):
        return self.game.phase == "over" or bool(self.rounds) and self.game.round > self.rounds

    def write(self, line, /, **details):
        with self.log_file.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"at": now(), "line": line, **details}, ensure_ascii=False) + "\n")
        self.lines += 1

    def save(self):
        new = self.game.events[self.told:]
        for event in new:
            self.write("event", **event)
        self.told = len(self.game.events)
        state = {"rules": self.rules, "model": self.model, "ai": self.ai, "calls": self.calls, "log_lines": self.lines, "events_told": self.told, "game": self.game.save()}
        temp = self.state_file.with_suffix(".tmp")
        temp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        for wait in (.1, .3, 1, 3, None):  # on Windows a virus scanner can hold the file for a moment
            try:
                os.replace(temp, self.state_file)
                break
            except PermissionError:
                if wait is None:
                    raise
                time.sleep(wait)
        story = [text for text in map(tell, new) if text]
        if story:
            with self.story_file.open("a", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(story) + "\n")
        for line in "\n".join(story).split("\n") if story else []:
            show(line)

    def ask(self, who, moment, schema, briefing, report):
        """Runs in its own thread. Asks one player, and asks again if the answer can't be used."""
        for attempt, wait in enumerate((0, *WAITS), 1):
            time.sleep(wait)
            with self.lock:
                if self.max_calls and self.calls >= self.max_calls:
                    raise Stop("call limit", f"{self.calls} Claude calls made")
                self.calls += 1
            answer, facts = ask_claude(self.ai if who == AI else self.model, schema, briefing, report)
            with self.lock:
                self.write("call", **moment, player=who, attempt=attempt, report=report, answer=answer, **facts)
            if answer is not None:
                return answer
            if why_failed(facts["error"]) != "failed":
                break
        raise Stop(why_failed(facts["error"]), facts["error"])

    def play_round(self):
        """Everybody who has to answer now is asked at the same time."""
        game, problems = self.game, []
        moment = {"round": game.round, "year": game.year, "phase": game.phase}
        with ThreadPoolExecutor(self.at_once) as pool:
            jobs = {pool.submit(self.ask, who, moment, game.schema(who), game.briefing(who), game.report(who)): who for who in list(game.waiting)}
            for job in as_completed(jobs):
                try:
                    answer = job.result()
                except Stop as stop:
                    problems.append(stop)
                else:
                    with self.lock:
                        game.answer(jobs[job], answer)
                        self.save()
        if problems:
            stop = max(problems, key=lambda p: EXIT[p.why])
            self.write("stopped", why=stop.why)
            self.save()
            raise stop

    def play(self):
        while not self.finished():
            self.play_round()
        return self.game.score()


def show(line):
    """Everybody has a colour, but only on a real screen, never in a file."""
    if sys.stdout.isatty():
        first = re.match(r"\s*(\w+)", line)
        colour = COLOURS.get(first[1]) if first else None
        if "'s diary: " in line or "To the next leader: " in line:
            colour = 90
        elif line.startswith("YEAR") or "   ** " in line:
            colour = 1
        line = f"\033[{colour}m{line}\033[0m" if colour else line
    print(line, flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    os.system("")  # lets older Windows terminals show colours
    p = argparse.ArgumentParser(description="Play the next 1,000 years with Claude.")
    p.add_argument("--model", default="sonnet", help="who plays the three human peoples")
    p.add_argument("--ai", help="who plays the AI (default: the same model)")
    p.add_argument("--name", help="folder name in runs/ (default: claude-<model>)")
    p.add_argument("--seed", type=int, default=1, help="the luck of the game: which droughts, diseases and eruptions come when")
    p.add_argument("--rehearsal", action="store_true", help="two practice rounds. They never count")
    p.add_argument("--max-calls", type=int, default=250, help="stop after this many calls (0 = no limit)")
    p.add_argument("--at-once", type=int, default=4, help="how many calls run at the same time. Use 1 on a slow computer")
    a = p.parse_args()
    ai, name = a.ai or a.model, a.name or f"claude-{a.model}"
    if not re.fullmatch(r"[\w.-]+", name) or not name.strip("."):
        p.error("names may hold only letters, digits, dots, dashes and underscores")
    try:
        if a.rehearsal:
            runner = Runner(HERE / "trials" / name, a.model, ai, seed=a.seed + 1000, rounds=2, max_calls=a.max_calls, at_once=max(1, a.at_once))
            runner.play()
            print(f"\nThe rehearsal is over after {runner.calls} Claude calls. It doesn't count.", flush=True)
        else:
            runner = Runner(HERE / "runs" / name, a.model, ai, seed=a.seed, max_calls=a.max_calls, at_once=max(1, a.at_once))
            s = runner.play()
            print(f"\n{HOW[s['how']]} {billions(s['people'])} people in {runner.game.year}, after {runner.calls} Claude calls.", flush=True)
    except Stop as stop:
        print(f"\nStopped, {stop}\nThe game is saved. Run the same command again to carry on.", flush=True)
        sys.exit(EXIT[stop.why])


if __name__ == "__main__":
    main()
