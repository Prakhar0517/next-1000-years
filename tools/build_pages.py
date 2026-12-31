"""python tools/build_pages.py: writes the pages in docs/. Each one is a single file that needs nothing else.

docs/index.html is the replay of the games in runs/. docs/futures.html runs thousands of futures with dice.
Before the first game is finished, docs/index.html leads to the futures.
"""
import json

from gamelog import ROOT, all_games

REPO = "https://github.com/Prakhar0517/next-1000-years"
SITE = "https://prakhar0517.github.io/next-1000-years"
WEB, DOCS = ROOT / "web", ROOT / "docs"


def fill(page, **parts):
    text = (WEB / page).read_text(encoding="utf-8")
    for key, value in parts.items():
        assert text.count(f"/*{key}*/") == 1, key
        text = text.replace(f"/*{key}*/{{}}", value).replace(f"/*{key}*/[]", value).replace(f"/*{key}*/", value)
    return text


def read(name):
    return (WEB / name).read_text(encoding="utf-8").strip()


def write(name, text):
    DOCS.mkdir(exist_ok=True)
    (DOCS / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote docs/{name}, {len(text) // 1024} KB")


def build(games):
    safe = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")  # nothing a player writes can end the script
    same = {"FONTS": read("fonts.css"), "GLOBE": read("globe.js"), "MAPS": read("maps.json")}
    write("futures.html", fill("future.html", MODEL=read("model.js"), RESULT=read("results.json"), **same))
    if games:
        write("index.html", fill("played.html", **same, GAMES=safe([{"name": g["name"], "model": g["model"], "ai": g["ai"], "events": g["events"]} for g in games])))
    else:
        write("index.html", '<!DOCTYPE html><meta charset="utf-8"><title>The next 1,000 years</title><meta http-equiv="refresh" content="0;url=futures.html"><a href="futures.html">The next 1,000 years</a>\n')
    (DOCS / ".nojekyll").write_text("")


if __name__ == "__main__":
    build(all_games())
