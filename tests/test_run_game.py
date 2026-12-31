"""The program that plays the game: saving, carrying on, and stopping for a good reason. Claude itself is replaced by a stand-in."""
import json
import random
import re
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import run_game
from run_game import Runner, Stop, clean, records, why_failed

LIMIT = "You've hit your session limit. It resets at 3am"


class FakeClaude:
    """Answers like a player who follows the schema. The answer depends only on what it is told, so a game can be repeated."""

    def __init__(self, fail=None):
        self.fail, self.calls, self.lock = fail or {}, 0, threading.Lock()  # fail: {number of the call: error text}

    def __call__(self, model, schema, briefing, report):
        with self.lock:
            self.calls += 1
            error = self.fail.get(self.calls)
        if error:
            return None, {"model_asked_for": model, "error": error}
        rng = random.Random(briefing + report)
        return {k: self.value(v, rng) for k, v in schema["properties"].items()}, {"model_asked_for": model, "duration_ms": 5}

    def value(self, v, rng):
        if "enum" in v:
            return v["enum"][int(rng.random() * len(v["enum"]))]
        if v["type"] == "array":
            x = v["items"]
            return [self.value(x, rng) if "enum" in x else {k: self.value(y, rng) for k, y in x["properties"].items()} for _ in range(2)]
        return f"words\u2028 {int(rng.random() * 1000)}"  # a character that some tools take for a line break


class Play(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        for name, value in (("show", lambda line: None), ("WAITS", (0, 0))):
            patch = mock.patch.object(run_game, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def run_with(self, claude, folder="a", **more):
        with mock.patch.object(run_game, "ask_claude", claude):
            runner = Runner(self.folder / folder, "sonnet", "sonnet", **more)
            runner.play()
            return runner

    def events(self, folder="a"):
        lines = [json.loads(x) for x in records(self.folder / folder / "log.jsonl")]
        return [{k: v for k, v in x.items() if k not in ("at", "line")} for x in lines if x["line"] == "event"]

    def test_a_whole_game_is_played_and_recorded(self):
        runner = self.run_with(FakeClaude())
        self.assertEqual(runner.game.phase, "over")
        self.assertEqual(self.events(), runner.game.events)
        self.assertIn("YEAR 2026", (self.folder / "a" / "story.txt").read_text(encoding="utf-8"))

    def test_a_stopped_game_carries_on_as_if_nothing_had_happened(self):
        self.run_with(FakeClaude(), "whole")
        for at in (2, 3, 7, 18):
            with self.assertRaises(Stop) as stop:
                self.run_with(FakeClaude({at: LIMIT}), f"stopped {at}")
            self.assertEqual(stop.exception.why, "usage limit")
            self.run_with(FakeClaude(), f"stopped {at}")
            self.assertEqual(self.events(f"stopped {at}"), self.events("whole"))

    def test_answers_that_arrived_before_a_stop_are_not_asked_for_again(self):
        with self.assertRaises(Stop):
            self.run_with(FakeClaude({3: LIMIT}))
        again = FakeClaude()
        with mock.patch.object(run_game, "ask_claude", again):
            Runner(self.folder / "a", "sonnet", "sonnet", max_calls=5).play_round()
        self.assertEqual(again.calls, 1)

    def test_a_bad_answer_is_asked_for_again(self):
        self.assertEqual(self.run_with(FakeClaude({2: "no structured_output"})).game.phase, "over")

    def test_it_stops_when_a_call_keeps_failing(self):
        with self.assertRaises(Stop) as stop:
            self.run_with(FakeClaude({n: "blocked" for n in range(1, 30)}))
        self.assertEqual(stop.exception.why, "failed")

    def test_it_stops_at_the_call_limit(self):
        with self.assertRaises(Stop) as stop:
            self.run_with(FakeClaude(), max_calls=10)
        self.assertEqual(stop.exception.why, "call limit")
        self.assertLessEqual(json.loads((self.folder / "a" / "state.json").read_text(encoding="utf-8"))["calls"], 10)

    def test_half_a_record_from_a_crash_is_dropped(self):
        with self.assertRaises(Stop):
            self.run_with(FakeClaude({9: LIMIT}))
        with (self.folder / "a" / "log.jsonl").open("a", encoding="utf-8") as f:
            f.write('{"line": "event", "event": "half a li')
        self.run_with(FakeClaude())
        self.run_with(FakeClaude(), "whole")
        self.assertEqual(self.events(), self.events("whole"))

    def test_a_game_cannot_change_its_rules_halfway(self):
        with self.assertRaises(Stop):
            self.run_with(FakeClaude({9: LIMIT}))
        with mock.patch.object(run_game, "rules", lambda: "other rules"), self.assertRaises(SystemExit):
            self.run_with(FakeClaude())

    def test_a_rehearsal_ends_early(self):
        self.assertEqual(self.run_with(FakeClaude(), rounds=2).game.round, 3)


class Errors(unittest.TestCase):
    def test_reasons(self):
        self.assertEqual(why_failed(LIMIT), "usage limit")
        self.assertEqual(why_failed("Invalid API key. Please run /login"), "not signed in")
        self.assertEqual(why_failed("safeguards flagged this message"), "failed")

    def test_nothing_private_ends_up_in_the_log(self):
        text = clean(r"C:\Users\somebody\next-1000-years\x.py failed for a.b@mail.com, session 01234567-89ab-cdef-0123-456789abcdef sk-ant-12345")
        self.assertFalse(re.search(r"somebody|mail\.com|89ab|sk-ant", text), text)


if __name__ == "__main__":
    unittest.main()
