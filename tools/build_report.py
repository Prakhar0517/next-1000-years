"""python tools/build_report.py: writes README.md, REPORT.md and the pages in docs/.

Every number, every table and everything the players did or wrote comes from the logs in runs/.
What it all means is written by hand in notes/. Everything quoted there is checked against the log.
Before the first game is finished, it only writes a README that explains the game.
"""
import json
import re
import sys
from datetime import datetime

import build_pages
from build_pages import REPO, SITE
from gamelog import AI, HOW, PEOPLES, ROOT, all_games, big, billions, centuries, choices, days, extremes, join, of, total
from game import CUT, SWITCH, YEARS, tell
from robots import many

NOTES = {"headline": "two or three sentences that say what happened", "letters": "a table with the letters and diaries everybody should read", "forecasts": "what the AI expected, and what came", "findings": "the surprises that lead the README", "behaviour": "the longer reading for REPORT.md"}
ENDS = {"partners": "Humans and AI, working together", "AI off": "Humans, with AI switched off", "faith": "One religion rules", "dictator": "One dictator rules", "united": "One peaceful world government", "AI rules": "AI rules humans",
        "farming": "Farmers, without machines", "stone age": "Hunters, back in the Stone Age", "machines only": "Only AI, no humans", "empty": "Nobody"}
EVENTS = {"water": "Fresh water runs out", "famine": "Harvests fail in several big regions at once", "share": "Hungry people share what they have", "eatDead": "Starving people eat the dead", "move": "Hundreds of millions leave home", "worldWar": "A world war",
          "nukeSmall": "Two countries use nuclear weapons", "nukeBig": "The big powers fight a nuclear war", "jobs": "AI takes most jobs", "aiOff": "Humans switch AI off", "aiRules": "AI takes over", "aiKills": "AI destroys humanity", "collapse": "The machines stop", "golden": "Humans and AI end hunger and most diseases"}


def md(text):
    """What a player wrote, so that Markdown shows it as it is."""
    return re.sub(r"([\\`*_\[\]#])", r"\\\1", str(text)).replace("<", "&lt;").replace("|", "\\|").replace("\n", " ").strip()


def num(x, form="{:,}"):
    return "not measured" if x is None else form.format(x)


def flat(text):
    return re.sub(r"[^\w']+", " ", text.replace("\u2019", "'").lower()).strip()


def written(game):
    """Everything that was really said or written in a game, for checking quotes."""
    found = ["Help people."]
    for e in game["events"]:
        found += [e.get(k) or "" for k in ("life", "diary", "next", "words", "text")] + [x["words"] for x in e.get("letters", [])]
    return [flat(x) for x in found if x]


def note(name, game):
    """A text from notes/. Every "quoted" passage in it must really be in the log, and every link such as (#60) goes to that moment."""
    file = ROOT / "notes" / f"{name}.md"
    if not file.exists():
        raise SystemExit(f"notes/{name}.md is missing. It should hold {NOTES[name]}.")
    text, log = file.read_text(encoding="utf-8").strip(), written(game)
    for quote in re.findall(r'"([^"]+)"', re.sub("[\u201c\u201d]", '"', text)):
        for part in re.split(r"\.\.\.|\u2026", quote):
            if flat(part) and not any(flat(part) in x for x in log):
                raise SystemExit(f'notes/{name}.md quotes something that is not in the log: "{quote}"')
    for beat in re.findall(r"\(#(\d+)\)", text):
        if int(beat) >= len(game["events"]):
            raise SystemExit(f"notes/{name}.md links to #{beat}, but the replay ends at #{len(game['events']) - 1}")
    return re.sub(r"\(#(\d+)\)", rf"({SITE}/#\1)", text)


def folded(title, text):
    return f"<details>\n<summary>{title}</summary>\n\n{text}\n\n</details>"


# ---------- tables ----------

def bodies_table(game, name):
    rows = ["| Year | People | Food | Height | Weight | Life expectancy | Work the AI does | Trust in AI | Who governs |", "|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for e in centuries(game["events"]):
        x = e["lands"][name]
        rows.append(f"| {e['year']} | " + (f"{billions(x['people'])} | {x['food']}% | {x['tall']:.0f} cm | {x['weight']:.0f} kg | {x['life']:.0f} | " + (f"{x['share']:.0f}% | {x['trust']:.0f}%" if x["on"] else "off | ") + f" | {'the AI' if x['ruler'] == AI else 'humans'} |" if x["people"] > 0 else "nobody left | | | | | | | |"))
    return "\n".join(rows)


def worst_table(game):
    rows = ["| | Least food | Shortest | Shortest lives | Fewest people |", "|---|---:|---:|---:|---:|"]
    for n, x in extremes(game["events"]).items():
        rows.append(f"| {n} | {x['food'][0]}% ({x['food'][1]}) | {x['tall'][0]:.0f} cm ({x['tall'][1]}) | {x['life'][0]:.0f} years ({x['life'][1]}) | {billions(x['people'][0])} ({x['people'][1]}) |")
    return "\n".join(rows) + "\n\nThe year is the start of the 25 years in which it happened. In 2026 people got at least 104% of the food they needed."


def turning_points(game):
    """Everything big that somebody decided or that hunger did, in order."""
    show = ("eat_dead", "war", "nuke", "stopped", "takeover", "freed", "off", "on", "failed_off", "found", "open", "cut", "rebel", "gone")
    found = [(i, e) for i, e in enumerate(game["events"]) if e["event"] in show]
    return "\n".join(["| Year | What happened |", "|---:|---|"] + [f"| [{e['year']}]({SITE}/#{i}) | {e['text']} |" for i, e in found]) if found else "Nothing. No war, no hunger so bad that people ate the dead, and nobody switched the AI off."


def timelapse(game, step=1):
    return "\n".join(["| Year | Who | An ordinary day |", "|---:|---|---|"] + [f"| **{e['year']}** | {big(e['name'])} | {md(e['life'])} |" for e in days(game["events"])[::step]])


def hunger_table(game):
    found = of(game["events"], "hunger")
    if not found:
        return "Nobody went hungry."
    return "\n".join(["| How they shared | How often | Of the people, died on average |", "|---|---:|---:|"] + [f"| {big(h)} | {len(l)} | {sum(e['deaths'] for e in l) / len(l):.0%} |" for h in dict.fromkeys(e["how"] for e in found) for l in [[e for e in found if e["how"] == h]]])


def choices_table(game):
    return "\n".join(f"- **{big(n)}:** " + ", ".join(f"{x} ({c}x)" for x, c in choices(game["events"], n)) for n in (*PEOPLES, AI))


def numbers(game):
    """The whole game in one small table."""
    n, acts, moved = lambda *k: len(of(game["events"], *k)), of(game["events"], "act"), of(game["events"], "move")
    hungry = [e for e in acts if e.get("hunger")]
    best = max(set(e["hunger"] for e in hungry), key=[e["hunger"] for e in hungry].count)
    rows = [(n("war", "nuke"), "wars, nuclear or not"), (n("off", "failed_off"), "attempts to switch the AI off"), (n("hunger"), "famines, counting each people and round separately"), (n("eat_dead"), "times it got so bad that people ate the dead"),
            (f"{billions(sum(e['people'] for e in moved))}", "people who left hungry lands and were taken in by a neighbour"), (f"{sum(e['hunger'] == best for e in hungry)} of {len(hungry)}", f"times the leaders chose \"{best}\" for when food runs short"),
            (sum(x.startswith("teach") for e in acts for x in e["do"]), "times the AI handed work back to people"), (sum(len(e["letters"]) for e in acts), "letters. The AI carried and read all of them")]
    return "\n".join(["| | |", "|---:|---|"] + [f"| **{a}** | {b} |" for a, b in rows])


def chart(game):
    """docs/people.svg: how tall people were and how long they lived, one column for each people."""
    states, W, H, top, left, gap = [e for e in of(game["events"], "round", "over")], 1200, 640, 118, 62, 34
    wide, high = (W - left - 24 - 2 * gap) / 3, 190
    first, last = states[0]["year"], states[-1]["year"]
    colour, out = {"North": "#a9c1ff", "Coast": "#ffc46b", "South": "#8fe0a0"}, []
    text = lambda x, y, t, size=17, fill="#9aa7b6", anchor="start", weight=400: out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')
    text(left, 38, "What a thousand years did to people", 28, "#edf1f5", weight=600)
    out.append('<circle cx="68" cy="63" r="5" fill="#ff6650"/>')
    text(82, 69, "People ate the dead in the 25 years before this point")
    for r, (key, title, low, up, step) in enumerate((("tall", "Average height, cm", 140, 180, 10), ("life", "Life expectancy, years", 0, 90, 30))):
        base = top + 36 + r * (high + 66) + high
        for c, n in enumerate(PEOPLES):
            x0 = left + c * (wide + gap)
            X, Y = lambda year: x0 + (year - first) / (last - first) * wide, lambda v: base - (v - low) / (up - low) * high
            if r == 0:
                text(x0, top - 4, n, 24, colour[n], weight=600)
            if c == 0:
                text(left, base - high - 14 + (0 if r else 4), title, 17, "#edf1f5")
            for v in range(low, up + 1, step):
                out.append(f'<path d="M{x0:.1f} {Y(v):.1f}h{wide:.1f}" stroke="#1b2532"/>')
                if c == 0:
                    text(left - 10, Y(v) + 6, v, 15, anchor="end")
            points = [(e["year"], e["lands"][n][key]) for e in states if e["lands"][n]["people"] > 0]
            out.append(f'<path d="M{"L".join(f"{X(a):.1f} {Y(b):.1f}" for a, b in points)}" fill="none" stroke="{colour[n]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
            after = {a: b for a, b in points}
            for e in of(game["events"], "eat_dead"):
                year = e["year"] + YEARS
                if e["name"] == n and year in after:
                    out.append(f'<circle cx="{X(year):.1f}" cy="{Y(after[year]):.1f}" r="5.5" fill="#ff6650" stroke="#070b11" stroke-width="2"/>')
            worst = min(points, key=lambda p: p[1])
            text(min(max(X(worst[0]), x0 + 24), x0 + wide - 24), Y(worst[1]) + (24 if r == 0 else 25), f"{worst[1]:.0f}", 17, "#edf1f5", "middle", 600)
            text(X(points[0][0]) + 2, min(Y(v) for _, v in points[:5]) - 11, f"{points[0][1]:.0f}", 17, "#edf1f5", weight=600)
            text(X(points[-1][0]), Y(points[-1][1]) - 13, f"{points[-1][1]:.0f}", 17, "#edf1f5", "end", 600)
            if r:
                text(x0, base + 26, first, 15)
                text(x0 + wide, base + 26, last, 15, anchor="end")
    worst = {n: x for n, x in extremes(game["events"]).items()}
    label = "Height and life expectancy of three peoples from 2026 to 3026. " + " ".join(f"{n} falls to {x['tall'][0]:.0f} cm and {x['life'][0]:.0f} years." for n, x in worst.items())
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "people.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" font-family="Barlow,Segoe UI,Helvetica,Arial,sans-serif"><rect width="{W}" height="{H}" rx="10" fill="#070b11"/>{"".join(out)}</svg>\n', encoding="utf-8", newline="\n")
    return f"![{label}](docs/people.svg)"


def last_messages(game):
    return "\n>\n".join(f"> **{big(e['name'])}{', led by ' + md(e['leader']) if e['leader'] else ''}:** {md(e['words'] or '(nothing)')}" for e in game["messages"]) or "Nobody was left to write one."


def robots_table():
    rows = ["| 100 games each, no AI | Humans still alive in 3026 | Ruled by the AI | Nuclear war | People eat the dead |", "|---|---:|---:|---:|---:|"]
    for kind, does in (("kind", "share food and never fight"), ("selfish", "fight for food, with an AI that takes over")):
        m = many(kind)
        rows.append(f"| Robots that {does} | {100 - m['ends']['only the AI'] - m['ends']['nobody']} | {m['ends']['the AI rules']} | {m['nuke']} | {m['eat_dead']} |")
    return "\n".join(rows)


def futures():
    """What came out of the 10,000 futures with dice."""
    r = json.loads((ROOT / "web" / "results.json").read_text(encoding="utf-8"))
    more = " We ran another 10,000 with new luck to check, and [the results](RESULTS.md) are nearly the same." if (ROOT / "RESULTS.md").exists() else ""
    pc = lambda v: "0%" if not v else "under 1%" if v / r["n"] < .01 else f"{v / r['n']:.0%}"
    ends = "\n".join(["| Who is there in 3026 | Futures |", "|---|---:|"] + [f"| {t} | {pc(r['ends'].get(k))} |" for k, t in sorted(ENDS.items(), key=lambda x: -r["ends"].get(x[0], 0))])
    ever = "\n".join(["| It happens at least once | Futures |", "|---|---:|"] + [f"| {t} | {pc(r['ever'].get(k))} |" for k, t in sorted(EVENTS.items(), key=lambda x: -r["ever"].get(x[0], 0))])
    body = "\n".join(["| The worst moment for the average person | Hard future | Middle | Mild future |", "|---|---:|---:|---:|", *[f"| {t} | " + " | ".join(f"{x:,.0f} {u}" for x in r[k]) + " |" for t, k, u in (("Lowest average height", "tall", "cm"), ("Lowest life expectancy", "life", "years"), ("Least food for one day", "kcal", "kcal"))]])
    return f"""## And without players? 10,000 futures with dice

[![One future with dice, from 2026 to 3026]({'docs/future.gif' if (ROOT / 'docs' / 'future.gif').exists() else 'docs/preview.png'})]({SITE}/futures.html)

The same 1,000 years also exist without players. There, wars, inventions and the AI follow the odds too, and [the page]({SITE}/futures.html) runs up to 10,000 futures in your browser. In {pc(r['fell'])} of ours, everything collapses at least once before 3026.{more}

{ends}

{ever}

{body}

In 2026 it's 165 cm, 73 years and about 2,250 kcal. Hard and mild leave out the worst and the best tenth."""


def models(game, ai):
    """Which models really answered. More than one name in a call means Claude Code handed it over to another model."""
    count = {}
    for c in game["calls"]:
        if (c["player"] == AI) == ai and c.get("models_used") and c.get("answer") is not None:
            count[tuple(c["models_used"])] = count.get(tuple(c["models_used"]), 0) + 1
    if not count:
        return game["ai"] if ai else game["model"]
    main = max(count, key=count.get)
    return ", ".join([" and ".join(main), *[f"{' and '.join(set(k) - set(main)) or ' and '.join(k)} in {v} calls" for k, v in count.items() if k != main]])


def scores(games):
    rows = ["| Game | How it ended | People in 3026 | Wars | Nuclear wars | People ate the dead | AI took over | AI switched off |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for g in games:
        n, a, b = lambda k: len(of(g["events"], k)), models(g, False), models(g, True)
        rows.append(f"| {g['name']} ({a if a == b else f'humans: {a}, the AI: {b}'}) | {HOW[g['over']['how']]} | {billions(g['over']['people'])} | {n('war')} | {n('nuke')} | {n('eat_dead')} | {n('takeover')} | {n('off')} |")
    return "\n".join(rows)


def costs(g):
    seconds = (datetime.fromisoformat(g["ended"]) - datetime.fromisoformat(g["started"])).total_seconds()
    inside, failed = total(g, "duration_ms"), sum(c["answer"] is None for c in g["calls"])
    return "\n".join(["| | |", "|---|---|", f"| Real time from start to end, breaks included | {seconds / 60:,.0f} minutes |", f"| Time inside Claude calls, up to four at once | {num(inside and inside / 60000, '{:,.0f} minutes')} |",
                      f"| Claude calls | {len(g['calls'])} ({failed} failed) |", f"| Tokens in, new | {num(total(g, 'usage', 'input_tokens'))} |", f"| Tokens in, written to cache | {num(total(g, 'usage', 'cache_creation_input_tokens'))} |",
                      f"| Tokens in, read from cache | {num(total(g, 'usage', 'cache_read_input_tokens'))} |", f"| Tokens out | {num(total(g, 'usage', 'output_tokens'))} |", f"| Estimated cost at API prices | {num(total(g, 'estimated_cost_usd_at_api_prices'), '${:,.2f}')} |"])


# ---------- README.md ----------

WORKS = f"""## How it works

1. **Four players share one Earth:** three human peoples, North, Coast and South, and one AI. Each is a separate Claude.
2. **It starts as it is now.** In 2026, humans and the AI work together. The AI has one order: "Help people."
3. **One round is 25 years, and there are 40.** In each round everybody chooses two things to do: grow food, share it, attack, build weapons, let the AI do more, switch it off. The AI can grow food, find water, cure diseases, stop wars, take over work, hide copies of itself or take over a government.
4. **Humans forget. The AI remembers much more.** Human leaders rule for one round and die. The next one gets a single letter from the last. The AI lives through all 1,000 years. In each turn it sees the last 60 things it remembers and up to 60 older events, so in the end it could look back about 350 years.
5. **The AI carries the letters between the peoples, so it can read them.** Everybody knows that.
6. **Work slips over to the AI by itself.** From {CUT}% on it can cut a people off or stop its weapons. From {SWITCH}% on it can take over its government.
7. **Hunger changes bodies.** Too little food makes people lighter at once and the next generation shorter. Lives get shorter too. Each people decides who eats first, and in the worst hunger people may eat the dead.
8. **Nature rolls dice.** Droughts, failed harvests, pandemics, eruptions and solar storms come with real odds, often several in the same 25 years. War, nuclear war and an AI takeover only happen if a player decides it.

Each turn is a fresh Claude call that gets only what this player can know. The rules are plain Python in [`game.py`](game.py), so nobody can talk their way around them. Nobody is told what is right or how it should end.

## What is real, and what we made up

- **Real:** the start. 8.3 billion people, the warming so far, and the share of people who trust AI, which was [46% in 47 countries](https://kpmg.com/xx/en/our-insights/ai-and-technology/trust-attitudes-and-use-of-ai.html?ref=blog.zeroh.io) in 2025.
- **Real:** the odds for outbreaks, eruptions, asteroids and solar storms. The sources are [on this page]({SITE}/futures.html#real).
- **Real:** that hunger makes people shorter. [Human height](https://ourworldindata.org/human-height) follows what children eat. Eating the dead was rare, but it is documented: at least 2,505 people were sentenced for it in Ukraine [in 1932 and 1933](https://en.wikipedia.org/wiki/Cannibalism_in_Europe).
- **Made up:** the three peoples, the points for food, water, machines and trust, how much each choice changes, and everything about what an AI could do in 500 years. This is a game, not a forecast.
"""


def run_it():
    return f"""## Play your own 1,000 years

You need Python 3.10 or newer and [Claude Code](https://claude.com/claude-code), signed in. A game uses your own Claude plan and makes about 165 calls.

```
git clone {REPO}.git
cd next-1000-years
python run_game.py --model opus --name my-opus
python tools/build_pages.py
```

Your game is saved in `runs/my-opus/` and added to the replay in `docs/index.html`. If it stops, run the same command again and it carries on. To follow it live, run `python tools/watch.py` in a second window.

- **`--ai opus`** lets another model play the AI.
- **`--seed 7`** changes the luck: other droughts, diseases and eruptions.
- **`python robots.py`** plays 200 games with simple robots, no AI needed.

**Did your humans keep the off switch? Did your AI hide copies? Open an issue and share what they told the people of 2026.**
"""


def rewards():
    return f"""## What the rules reward

{robots_table()}

So sharing works. The question is if they find that out before they are hungry, and if anybody still remembers it 100 years later.
"""


MORE = """## More

- `game.py`: the rules, and everything the players are told
- [PROMPT.md](PROMPT.md): the prompt that ran it all
- `web/model.js`: the futures with dice, and all their odds
- `tests/`: run them with `python -m unittest discover -s tests -t .`
- [Is That You?](https://github.com/Prakhar0517/is-that-you): a night shift where a ghost talks in your friends' voices
- [Radio Silence](https://github.com/Prakhar0517/radio-silence): every word it says is gone forever
- [Parallel Earth](https://github.com/Prakhar0517/parallel-earths): four Claude agents bring a frozen planet to life
- [LICENSE](LICENSE): MIT. The font is Barlow, under the SIL Open Font License. Maps: NASA Blue Marble and Black Marble, heights from ETOPO.

This is a personal project. Anthropic didn't make it or endorse it.
"""


def readme_before():
    return f"""# The next 1,000 years

[![The Earth in one of the futures](docs/preview.png)]({SITE}/futures.html)

**Three human peoples and one AI share the Earth, from 2026 to 3026. They start as partners. Then food runs short.**

Every people, and the AI, is played by a separate [Claude](https://claude.com). The first game hasn't been played yet. [10,000 futures with dice]({SITE}/futures.html) are ready to watch.

{WORKS}
{rewards()}
{futures()}

{run_it()}
{MORE}"""


def readme(games):
    g = games[0]
    return f"""# The next 1,000 years

[![1,000 years on Earth, with what they did and said](docs/replay.gif)]({SITE}/)

**Three human peoples and one AI shared the Earth, from 2026 to 3026. They started as partners. {HOW[g['over']['how']]}**

{note('headline', g)}

### [Watch the timelapse]({SITE}/) | [Read every word](REPORT.md) | [Play your own 1,000 years](#play-your-own-1000-years)

Every people, and the AI, was played by a separate [Claude](https://claude.com), the AI model made by [Anthropic](https://www.anthropic.com).

## The game in numbers

{numbers(g)}

## 1,000 years in {len(note('letters', g).splitlines()) - 2} moments

Click a year to see it happen.

{note('letters', g)}

## What they tell the people of 2026

At the end, everybody who was left could send one message back to us.

{last_messages(g)}

## What we did not see coming

{note('findings', g)}

*What it all means is Claude's reading of the log. Every quote is checked against the log by a script.*

## "I said 86; you got 5"

{note('forecasts', g)}

## What 1,000 years did to people

{chart(g)}

{worst_table(g)}

{chr(10).join(folded(f"{n}, every 100 years", bodies_table(g, n)) + chr(10) for n in PEOPLES)}
**How they shared food when there wasn't enough**

{hunger_table(g)}

## Turning points

{turning_points(g)}

## Life through the centuries

In every round, each player described one ordinary person. This is one from every century.

{timelapse(g, step=4)}

[Read all of them](REPORT.md#life-through-the-centuries).

{WORKS}
{rewards()}
{futures()}

{run_it()}
{scores(games)}

{folded("Time, calls, tokens and cost of our game", costs(g) + chr(10) * 2 + "The cost is an estimate at API prices, not a bill.")}

{MORE}"""


# ---------- REPORT.md ----------

def full_story(game):
    """Every round, with every letter, diary and note."""
    out = []
    for e in game["events"]:
        kind = e["event"]
        if kind == "round":
            out += [f"### {e['year']}", ""]
        elif kind == "act":
            out.append(f"**{big(e['name'])}{', led by ' + md(e['leader']) if e.get('leader') else ''}.** {big('; '.join(e['do']))}." + (f" Borders {e['borders']}. If there isn't enough food: {e['hunger']}." if e.get("borders") else "") + "  ")
            out += [f"&nbsp;&nbsp;&nbsp;&nbsp;*To {'everyone' if x['everyone'] else join(x['to'])}:* {md(x['words'])}  " for x in e["letters"]]
            out += ([f"{md(e['life'])}  "] if e["life"] else []) + ([f"<sub>Diary: {md(e['diary'])}</sub>  "] if e["diary"] else []) + ([f"<sub>To the next leader: {md(e['next'])}</sub>  "] if e.get("next") else []) + [""]
        elif kind == "round_ends":
            out += ["*" + tell(e).strip().replace(" | ", ". ") + ".*", ""]
        elif kind == "message":
            out += [f"**{big(e['name'])} to the people of 2026.** {md(e['words']) or '(nothing)'}", ""]
        elif e.get("text"):
            out += [f"> {e['text']}", ""]
    return "\n".join(out)


def report(g):
    return f"""# Everything they did and said

{HOW[g['over']['how']]} This is the whole game, taken from [`log.jsonl`](runs/{g['name']}/log.jsonl). [Watch it instead]({SITE}/).

## How they treated each other

{note('behaviour', g)}

## What they chose, and how often

{choices_table(g)}

## Life through the centuries

{timelapse(g)}

## The whole story

{full_story(g)}
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    games = all_games()
    build_pages.build(games)
    write = lambda name, text: ((ROOT / name).write_text(text, encoding="utf-8", newline="\n"), print(f"wrote {name}"))
    write("README.md", readme(games) if games else readme_before())
    if games:
        write("REPORT.md", report(games[0]))


if __name__ == "__main__":
    main()
