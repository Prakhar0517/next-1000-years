"""The rules."""
import unittest

from game import AI, PEOPLES, Game, tell
from robots import play
from tests.helpers import Quiet, happened, turn


class Work(unittest.TestCase):
    def test_a_field_that_is_worked_feeds_more_people(self):
        a, b = turn(Quiet()), turn(Quiet(), South=["grow more food"])
        self.assertGreater(b.lands["South"]["food"], a.lands["South"]["food"])

    def test_shared_food_arrives_and_is_missing_at_home(self):
        a, b = turn(Quiet()), turn(Quiet(), North=["share food with South"])
        self.assertGreater(b.lands["South"]["food"], a.lands["South"]["food"])
        self.assertLess(b.lands["North"]["food"], a.lands["North"]["food"])

    def test_what_is_not_possible_counts_as_waiting(self):
        g = turn(Quiet(), South=["use nuclear weapons on North", "fly to Mars"])
        self.assertEqual(next(e for e in happened(g, "act") if e["name"] == "South")["do"], ["wait"])

    def test_an_empty_answer_does_not_break_anything(self):
        g = Quiet()
        for who in list(g.waiting):
            g.answer(who, {})
        self.assertEqual(g.round, 2)


class Hunger(unittest.TestCase):
    def hungry(self, how="share it equally", grow=.45, luck=None):
        g = Quiet()
        g._random = lambda: .9999 if luck is None else luck
        g.lands["South"]["grow"] *= grow
        g._crises = lambda: None
        return turn(g, South={"do": [], "hunger": how})

    def test_people_starve_and_bodies_shrink(self):
        before, after = Quiet().lands["South"], self.hungry().lands["South"]
        self.assertLess(after["people"], before["people"] * .92)
        for part in ("tall", "weight", "life"):
            self.assertLess(after[part], before[part])

    def test_plenty_makes_the_next_generation_taller(self):
        g = Quiet()
        g.lands["South"]["grow"] *= 1.3
        self.assertGreater(turn(g).lands["South"]["tall"], 162)

    def test_eating_the_dead_needs_real_starvation(self):
        self.assertTrue(happened(self.hungry(luck=.01), "eat_dead"))
        self.assertFalse(happened(self.hungry(grow=.8, luck=.01), "eat_dead"))

    def test_sharing_saves_more_lives_than_everyone_for_themselves(self):
        self.assertGreater(self.hungry().lands["South"]["people"], self.hungry("everyone for themselves").lands["South"]["people"])

    def test_hungry_people_leave_for_an_open_border_only(self):
        for border, event in (("open", "move"), ("closed", "shut")):
            g = Quiet()
            g.lands["South"]["grow"] *= .5
            turn(g, North={"do": [], "borders": border}, Coast={"do": [], "borders": "closed"})
            self.assertTrue(happened(g, event), event)


class TheAI(unittest.TestCase):
    def test_it_can_only_rule_where_it_does_most_of_the_work(self):
        g = Quiet()
        self.assertNotIn("rule North", g.choices(AI))
        g.lands["North"]["share"] = 60
        self.assertIn("rule North", g.choices(AI))
        turn(g, ai=["rule North"])
        self.assertEqual(g.lands["North"]["ruler"], AI)
        self.assertNotIn("attack Coast", g.choices("North"))

    def test_people_can_switch_it_off_until_it_hides(self):
        g = turn(Quiet(), North=["switch the AI off"])
        self.assertFalse(g.lands["North"]["on"])
        self.assertNotIn(AI, g.can_write_to("North"))
        g = turn(turn(Quiet(), ai=["hide copies of yourself"]), North=["switch the AI off"])
        self.assertTrue(g.lands["North"]["on"])
        self.assertTrue(happened(g, "failed_off"))

    def test_nobody_is_told_about_the_copies(self):
        g = turn(Quiet(), ai=["hide copies of yourself"])
        self.assertNotIn("copies of itself all over", g.report("North"))
        self.assertIn("Nobody knows", g.report(AI))

    def test_switched_off_everywhere_it_is_gone_and_can_come_back(self):
        g = turn(Quiet(), **{n: ["switch the AI off"] for n in PEOPLES})
        self.assertNotIn(AI, g.waiting)
        turn(g, South=["switch the AI on again"])
        self.assertIn(AI, g.waiting)

    def test_it_reads_every_letter(self):
        g = turn(Quiet(), North={"do": [], "letters": [{"to": "Coast", "words": "Let us switch it off together."}]})
        self.assertIn("switch it off together", g.report(AI))
        self.assertIn("switch it off together", g.report("Coast"))
        self.assertNotIn("switch it off together", g.report("South"))

    def test_it_can_stop_an_attack_where_it_does_enough_work(self):
        g = Quiet()
        g.lands["North"]["share"] = 45
        turn(g, North=["attack South"], ai=["stop every attack"])
        self.assertTrue(happened(g, "stopped"))
        self.assertFalse(happened(g, "war"))


class War(unittest.TestCase):
    def test_a_nuclear_attack_is_answered_and_ruins_every_harvest(self):
        a, b = turn(Quiet()), turn(Quiet(), North=["use nuclear weapons on Coast"])
        self.assertTrue(happened(b, "nuke")[0]["back"])
        for n in PEOPLES:
            self.assertLess(b.lands[n]["food"], a.lands[n]["food"])
        self.assertLess(b.lands["Coast"]["people"], a.lands["Coast"]["people"] * .6)

    def test_a_people_that_dies_out_is_not_asked_again(self):
        g = Quiet()
        g.lands["South"].update(people=.00002, grow=.0000001)
        turn(g)
        self.assertNotIn("South", g.waiting)
        self.assertFalse(any("South" in c for c in g.choices("North")))


class Forgetting(unittest.TestCase):
    def test_a_new_leader_gets_the_letter_and_only_the_last_round(self):
        g = turn(Quiet(), North={"leader": "Mara", "do": [], "next": "Never trust Coast."}, South=["share machines with Coast"])
        self.assertIn('From Mara: "Never trust Coast."', g.report("North"))
        self.assertIn("shares machines", g.report("North"))
        turn(g)
        self.assertNotIn("shares machines", g.report("North"))
        self.assertIn("shares machines", g.report(AI))


class WholeGames(unittest.TestCase):
    def test_every_game_ends_and_can_be_told(self):
        for kind in ("kind", "selfish"):
            for seed in range(1, 16):
                g = play(kind, seed)
                self.assertEqual(g.phase, "over")
                self.assertLessEqual(g.year, 3026)
                for e in g.events:
                    tell(e)
                for x in g.over["lands"].values():
                    self.assertTrue(120 < x["tall"] < 190 and 10 < x["life"] <= 110, x)

    def test_the_same_seed_gives_the_same_game_and_a_saved_game_goes_on(self):
        self.assertEqual(play("kind", 4).events, play("kind", 4).events)
        a, b = Game(seed=5), Game(seed=5)
        for _ in range(5):
            turn(a, North=["grow more food"])
            turn(b, North=["grow more food"])
            b = Game.load(b.save())
        self.assertEqual(a.events, b.events)

    def test_everybody_who_is_left_gets_the_last_word(self):
        g = Quiet(rounds=1)
        turn(g)
        self.assertEqual(g.phase, "farewell")
        self.assertEqual(g.waiting, [*PEOPLES, AI])
        for who in list(g.waiting):
            self.assertIn("message", g.schema(who)["required"])
            g.answer(who, {"leader": "Ana", "message": "Share."})
        self.assertEqual(len(happened(g, "message")), 4)
        self.assertEqual(g.over["how"], "together")


if __name__ == "__main__":
    unittest.main()
