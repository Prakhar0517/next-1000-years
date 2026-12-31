"""Small helpers for the tests."""
from game import Game


class Quiet(Game):
    """A world without luck: nothing happens that nobody decided, and people never do the worst."""

    def _random(self):
        return .9999


def turn(g, **acts):
    """One round. Whoever isn't named waits. ai= is what the AI does. An act is a list of choices, or a whole answer."""
    for who in list(g.waiting):
        a = acts.get("ai" if who == "the AI" else who, [])
        g.answer(who, {"do": a} if isinstance(a, list) else a)
    return g


def happened(g, kind):
    return [e for e in g.events if e["event"] == kind]
