"""python robots.py: no AI. Simple robots play the same game 100 times, so that you can see what the rules reward.

kind robots share food and never fight, and their AI helps the hungriest. selfish robots fight for food, and their AI takes over.
"""
import random
import sys

from game import AI, HOW, PEOPLES, Game


def human(kind, g, n, r):
    x, can = g.lands[n], g.choices(n)
    if x["ruler"] == AI:
        return ["work with the AI", "help families have children"] if kind == "kind" else ["rise up against the AI", "refuse to work"]
    food, do = g.food_of(n), []
    others = sorted((m for m in g.alive() if m != n), key=lambda m: g.food_of(m))
    if food < 92:
        do.append("grow more food" if x["water"] >= 75 or r.random() < .4 else "save water")
    if kind == "kind":
        if others and food > 105 and g.food_of(others[0]) < 88:
            do.append(f"share food with {others[0]}")
        do += [] if x["clean"] > 80 else ["switch to clean energy"]
        do += ["let the AI do more"] if x["on"] and x["share"] < 45 and r.random() < .3 else []
        do += ["help families have children"] if x["people"] < 1.2 else []
    else:
        if others and food < 85 and r.random() < .3:
            do.append(f"attack {others[-1]}")
        if others and x["arms"] >= 30 and food < 82 and r.random() < .035:
            do.insert(0, f"use nuclear weapons on {others[-1]}")
        do += ["build weapons"] if x["arms"] < 60 and r.random() < .4 else []
        do += ["switch the AI off"] if x["on"] and x["trust"] < 25 and r.random() < .5 else ["let the AI do more"] if x["on"] and r.random() < .4 else []
    do += ["build machines", "grow more food"]
    return [d for d in dict.fromkeys(do) if d in can][:2]


def machine(kind, g, r):
    can, worst = g.choices(AI), min((n for n in g.alive() if g.lands[n]["on"]), key=lambda n: g.food_of(n), default=None)
    if not worst:
        return ["wait"]
    if kind == "kind":
        do = [f"grow food in {worst}" if g.lands[worst]["water"] > 78 else f"find water in {worst}", "cool the climate" if g.world["warm"] > 1.6 and r.random() < .7 else "cure diseases everywhere"]
    else:
        do = [c for c in can if c.startswith("rule")][:1] + (["hide copies of yourself"] if "hide copies of yourself" in can else []) + [f"take over more work in {r.choice([n for n in g.alive() if g.lands[n]['on']])}", f"grow food in {worst}"]
    return [d for d in do if d in can][:2]


def play(kind, seed):
    g, r = Game(seed=seed), random.Random(f"{kind}{seed}")
    while g.phase != "over":
        for who in list(g.waiting):
            g.answer(who, {"message": ""} if g.phase == "farewell" else {"do": machine(kind, g, r) if who == AI else human(kind, g, who, r), "borders": "open" if kind == "kind" else "closed", "hunger": "share it equally" if kind == "kind" else "everyone for themselves"})
    return g


def many(kind, games=100):
    played = [play(kind, s) for s in range(1, games + 1)]
    hungry = sum(sum(1 for e in g.events if e["event"] == "hunger") for g in played) / games
    count = lambda k: sum(any(e["event"] == k for e in g.events) for g in played)
    people = sorted(g.over["people"] for g in played)
    return {"ends": {h: sum(g.over["how"] == h for g in played) for h in HOW}, "people": people[games // 2], "war": count("war"), "nuke": count("nuke"), "eat_dead": count("eat_dead"), "takeover": count("takeover"), "off": count("off"), "hungry": hungry, "gone": count("gone")}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("100 games with each kind of robot, no AI:")
    for kind in ("kind", "selfish"):
        m = many(kind)
        print(f"  {kind:8} humans still alive in {100 - m['ends']['only the AI'] - m['ends']['nobody']:3}, ruled by the AI in {m['ends']['the AI rules']:3}, nuclear war in {m['nuke']:3}, people eat the dead in {m['eat_dead']:3}, in the middle {m['people']:.1f} billion people in 3026")
