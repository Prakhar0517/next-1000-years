"""What gets published: the report, the pages and the checks for quotes."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_gif  # noqa: E402
import build_pages  # noqa: E402
import build_report  # noqa: E402
import gamelog  # noqa: E402
from robots import play  # noqa: E402


def recorded(kind, seed, folder):
    """A robot game, written down the way run_game.py does it."""
    g = play(kind, seed)
    folder.mkdir(parents=True)
    lines = [{"at": "2026-12-26T10:00:00+00:00", "line": "game_created", "model": "robots", "ai": "robots", "seed": seed, "rules": "x"}] + [{"at": "2026-12-26T10:30:00+00:00", "line": "event", **e} for e in g.events]
    (folder / "log.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    return gamelog.load(folder)


class Tools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls.temp.name)
        cls.games = [recorded("kind", 3, cls.folder / "a"), recorded("selfish", 2, cls.folder / "b")]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def notes(self, text):
        (self.folder / "notes").mkdir(exist_ok=True)
        for name in build_report.NOTES:
            (self.folder / "notes" / f"{name}.md").write_text(text, encoding="utf-8")
        return mock.patch.object(build_report, "ROOT", self.folder)

    def test_every_game_can_be_reported(self):
        (self.folder / "web").mkdir(exist_ok=True)
        (self.folder / "web" / "results.json").write_text((ROOT / "web" / "results.json").read_text())
        for g in self.games:
            with self.notes("They were robots. [Look](#3)"):
                text = build_report.readme([g]) + build_report.report(g)
            self.assertIn("/#3)", text)
            self.assertNotIn("None", text)
            self.assertIn("Humans", gamelog.summary(g))

    def test_a_quote_that_nobody_said_is_refused(self):
        with self.notes('North said "we love the AI more than bread".'), self.assertRaises(SystemExit):
            build_report.note("headline", self.games[0])

    def test_before_the_first_game_the_readme_explains_it(self):
        self.assertIn("hasn't been played yet", build_report.readme_before())

    def test_the_pages_hold_everything_and_nothing_can_end_the_script(self):
        self.games[0]["events"][2]["diary"] = "</script><b>"
        with mock.patch.object(build_pages, "DOCS", self.folder / "docs"):
            build_pages.build(self.games)
        for name in ("index.html", "futures.html"):
            page = (self.folder / "docs" / name).read_text(encoding="utf-8")
            for key in ("FONTS", "GLOBE", "MAPS", "GAMES", "MODEL", "RESULT"):
                self.assertNotIn(f"/*{key}*/", page)
            self.assertEqual(page.count("</script>"), page.count("<script"))

    def test_the_film_has_the_first_and_the_last_moment(self):
        for g in self.games:
            film = build_gif.beats(g["events"])
            self.assertEqual([n for n, _, _ in film], list(range(len(film))))


if __name__ == "__main__":
    unittest.main()
