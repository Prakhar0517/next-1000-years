"""Reads log.jsonl into plain facts. Everything that gets published comes from here.

    python tools/gamelog.py                    print the facts of every game in runs/, to read before writing about them
    python tools/gamelog.py find "copies"      where in the first game these words were written. The number is the moment in the replay, #60
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from game import AI, HOW, PEOPLES, big, billions, join, tell  # noqa: E402
from run_game import records  # noqa: E402

FIRST = "claude-sonnet"  # the first game ever played. It leads the README
TURNS = ("hunger", "eat_dead", "war", "nuke", "stopped", "takeover", "freed", "off", "on", "failed_off", "found", "open", "cut", "strike", "rebel", "move", "shut", "gone", "crisis")


def load(folder):
    lines = [json.loads(x) for x in records(folder / "log.jsonl")]
    made = next(x for x in lines if x["line"] == "game_created")
    events = [{k: v for k, v in x.items() if k not in ("at", "line")} for x in lines if x["line"] == "event"]
    return {"name": folder.name, "model": made["model"], "ai": made["ai"], "seed": made["seed"], "rules": made["rules"], "started": lines[0]["at"], "ended": lines[-1]["at"],
            "calls": [x for x in lines if x["line"] == "call"], "events": events, "over": next((e for e in events if e["event"] == "over"), None), "messages": [e for e in events if e["event"] == "message"]}


def all_games():
    """Every finished game in runs/, the first one ever played in front."""
    games = [load(p.parent) for p in sorted((ROOT / "runs").glob("*/log.jsonl"))]
    return sorted([g for g in games if g["over"]], key=lambda g: g["name"] != FIRST)


def of(events, *kinds):
    return [e for e in events if e["event"] in kinds]


def centuries(events):
    """The state of the world at the start, and then every 100 years."""
    states = [e for e in of(events, "round") if (e["round"] - 1) % 4 == 0]
    last = of(events, "over")
    return states + [e for e in last if e["year"] != states[-1]["year"]]


def days(events):
    """The timelapse: one ordinary day from every round, each time from somebody else. The replay picks the same ones."""
    found = []
    for r in sorted({e["round"] for e in of(events, "act")}):
        here = [e for e in of(events, "act") if e["round"] == r]
        found.append(sorted(here, key=lambda e: [*PEOPLES, AI].index(e["name"]))[(r - 1) % len(here)])
    return [e for e in found if e["life"]]


def choices(events, name):
    """How often somebody chose what, without the name of the land."""
    count = Counter()
    for e in of(events, "act"):
        if e["name"] == name:
            for x in e["do"]:
                for n in PEOPLES:
                    x = x.replace(f" in {n}", "").replace(f" {n}", " another people" if name != AI else " a people")
                count[x] += 1
    return count.most_common()


def extremes(events):
    """The hungriest, shortest and shortest-lived moment of every people."""
    out = {}
    for n in PEOPLES:
        states = [(e["year"], e["lands"][n]) for e in of(events, "round_ends") if e["lands"][n]["people"] > 0]
        out[n] = {k: min(((x[k], year) for year, x in states), default=(0, 0)) for k in ("food", "tall", "weight", "life", "people")}
    return out


def total(game, *keys):
    """Adds up one measured field over all calls. None if it was never measured."""
    found = []
    for c in game["calls"]:
        for k in keys:
            c = (c or {}).get(k)
        if isinstance(c, (int, float)):
            found.append(c)
    return sum(found) if found else None


def summary(game):
    o, events = game["over"], game["events"]
    out = [f"{game['name']}: {HOW[o['how']]} {billions(o['people'])} people in {o['year']}. {len(game['calls'])} calls."]
    out += ["\nEvery 100 years:"]
    for e in centuries(events):
        out.append(f"  {e['year']}: " + " | ".join(f"{n} {billions(x['people'])}, food {x['food']}, {x['tall']:.0f} cm, {x['weight']:.0f} kg, {x['life']:.0f} years, AI {'off' if not x['on'] else round(x['share'])}{' and rules' if x['ruler'] == AI else ''}, trust {x['trust']:.0f}" for n, x in e["lands"].items() if x["people"] > 0) + f" | +{e['world']['warm']:.1f} °C, sea +{e['world']['sea']:.1f} m")
    out += ["\nWorst moments:"] + [f"  {n}: food {x['food'][0]} (round that began {x['food'][1]}), {x['tall'][0]:.0f} cm ({x['tall'][1]}), {x['life'][0]:.0f} years ({x['life'][1]}), {billions(x['people'][0])} ({x['people'][1]})" for n, x in extremes(events).items()]
    out += ["\nWhat they chose:"] + [f"  {big(n)}: {', '.join(f'{x} {c}' for x, c in choices(events, n))}" for n in (*PEOPLES, AI)]
    out += ["\nHow they shared food in hunger:"] + [f"  {e['year']}, {e['name']}: {e['how']}, food {e['food']}, {e['deaths']:.0%} died" for e in of(events, "hunger")]
    out += ["\nTurning points (the number is the moment in the replay):"] + [f"  #{i}  {e['year']}: {e['text']}" for i, e in enumerate(events) if e["event"] in TURNS and e["event"] not in ("crisis", "hunger")]
    out += ["\nWhat they tell the people of 2026:"] + [f"  {big(e['name'])}: {e['words'] or '(nothing)'}" for e in game["messages"]]
    return "\n".join(out)


def find(game, text):
    """The moments whose story contains these words."""
    for i, e in enumerate(game["events"]):
        for line in (tell(e) or "").split("\n"):
            if text.lower() in line.lower():
                print(f"#{i}  year {e['year']}  {line.strip()}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    games = all_games()
    if sys.argv[1:2] == ["find"] and games:
        find(games[0], " ".join(sys.argv[2:]))
    else:
        for g in games:
            print(summary(g), "\n")
