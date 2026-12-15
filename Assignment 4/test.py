# Final Week Survival | ITM 352 F26 Assignment 4
# Ziyan He and Ziling He
# Automated tests for the game rules, data analysis and charts.
# AI helped write these tests to check our game rules and data analysis.
import json
import random
import unittest

import game


def new_player(avatar="female1"):
    return game.new_game({"name": "Test Player", "avatar": avatar})


def play_game(avatar, seed):
    # Use the same random seed so we can repeat the test.
    random.seed(seed)
    player = new_player(avatar)
    for day in range(1, 15):
        assert player["day"] == day
        player["recap_pending"] = False
        if player["encounter"]:
            if player["encounter"]["type"] == "cat":
                success, message = game.respond_encounter(player, "adopt", cat_name="Mochi")
            else:
                success, message = game.respond_encounter(player, "decline")
            assert success, message
        game.perform_activity(player, "rest")
        course = ["accounting", "itm", "statistics"][(day - 1) % 3]
        game.perform_activity(player, "study", course)
        game.perform_activity(player, "work")
        game.perform_activity(player, "rest")
        game.next_day(player)
        assert len(player["daily_records"]) == day
        # Check that saving and loading JSON keeps the same data.
        player = json.loads(json.dumps(player))
        game.upgrade_game(player)
        game.validate_game(player)
    return player


class GameTests(unittest.TestCase):
    def test_01_characters(self):
        for avatar, profile in game.CHARACTERS.items():
            player = new_player(avatar)
            self.assertEqual(player["day"], 1)
            self.assertEqual(player["hours"], 8)
            for stat in ["gpa", "money", "energy", "happiness"]:
                self.assertEqual(player[stat], profile[stat])
            game.validate_game(player)
        self.assertEqual(len(game.CHARACTERS), 6)

    def test_02_study(self):
        player = new_player()
        before = player["gpa"]
        game.perform_activity(player, "study", "accounting")
        self.assertEqual(player["hours"], 6)
        self.assertAlmostEqual(player["gpa"], before + 0.12)
        self.assertEqual(player["courses"]["accounting"]["progress"], 20)

    def test_03_work_rest_socialize(self):
        player = new_player()
        game.perform_activity(player, "work")
        self.assertEqual(player["unpaid_wages"], 40)
        self.assertEqual(player["money"], 150)
        energy = player["energy"]
        game.perform_activity(player, "rest")
        self.assertEqual(player["energy"], min(100, energy + 30))
        happiness = player["happiness"]
        game.perform_activity(player, "socialize")
        self.assertEqual(player["money"], 130)
        self.assertEqual(player["happiness"], min(100, happiness + 25))
        self.assertEqual(player["hours"], 2)

    def test_04_invalid_actions(self):
        player = new_player()
        for activity, course in [("invalid", "accounting"), ("study", "invalid")]:
            before = json.dumps(player)
            game.perform_activity(player, activity, course)
            self.assertEqual(json.dumps(player), before)
        for stat, activity in [("energy", "study"), ("money", "socialize"), ("hours", "rest")]:
            player = new_player()
            player[stat] = 0
            before = json.dumps(player)
            game.perform_activity(player, activity)
            self.assertEqual(json.dumps(player), before)

    def test_05_payday(self):
        player = new_player()
        player["unpaid_wages"] = 80
        self.assertEqual(game.pay_wages(player), 0)
        player["day"] = 4
        self.assertEqual(game.pay_wages(player), 80)
        self.assertEqual(player["money"], 230)
        self.assertEqual(player["unpaid_wages"], 0)
        self.assertEqual(game.pay_wages(player), 0)

    def test_06_assignment_bonus(self):
        player = new_player()
        course = player["courses"]["accounting"]
        course["progress"] = 40
        game.perform_activity(player, "study", "accounting")
        self.assertEqual(course["assignment_status"], "completed")
        self.assertAlmostEqual(player["gpa"], 3.70)
        self.assertEqual(game.complete_assignment(player, course), "")
        self.assertAlmostEqual(player["gpa"], 3.70)

    def test_07_deadline_and_final(self):
        player = new_player()
        player["day"] = 6
        game.check_deadlines(player)
        self.assertEqual(player["courses"]["accounting"]["assignment_status"], "missed")
        player["day"] = 14
        player["courses"]["accounting"]["progress"] = 75
        game.check_deadlines(player)
        self.assertEqual(player["courses"]["accounting"]["exam_status"], "ready")
        self.assertEqual(player["courses"]["itm"]["exam_status"], "needs_review")

    def test_08_four_activities(self):
        player = new_player()
        self.assertEqual(set(player["activities"]), {"study", "work", "rest", "socialize"})
        # Old saves should still work after removing All-nighter.
        player["activities"]["all_nighter"] = {"gpa": 0.12, "energy": -35, "happiness": -15}
        game.upgrade_game(player)
        game.validate_game(player)
        self.assertNotIn("all_nighter", player["activities"])
        before = json.dumps(player)
        self.assertEqual(game.perform_activity(player, "all_nighter"), "Invalid activity.")
        self.assertEqual(json.dumps(player), before)

    def test_09_stat_limits_and_events(self):
        player = new_player()
        player.update(gpa=5, energy=-10, money=-5, happiness=120)
        game.check_stats(player)
        self.assertEqual([player[s] for s in ["gpa", "energy", "money", "happiness"]], [4, 0, 0, 100])
        game.apply_event(player, {"name": "Test", "message": "Test", "changes": {"gpa": -0.15}})
        self.assertEqual(player["events"][-1]["tone"], "negative")
        self.assertAlmostEqual(player["gpa"], 3.85)
        game.apply_event(player, {"name": "Test", "message": "Test", "changes": {"energy": 15}})
        self.assertEqual(player["events"][-1]["tone"], "positive")
        self.assertEqual(player["energy"], 15)
        self.assertEqual(new_player("male2")["good_event_chance"], 0.70)
        self.assertEqual(new_player()["good_event_chance"], 0.35)

    def test_10_cat(self):
        player = new_player()
        player["day"] = 8
        game.make_encounter(player)
        self.assertEqual(player["encounter"]["type"], "cat")
        self.assertFalse(game.respond_encounter(player, "adopt", cat_name="x" * 21)[0])
        self.assertTrue(game.respond_encounter(player, "adopt", cat_name="Boba")[0])
        self.assertEqual(player["cat_name"], "Boba")
        game.care_for_cat(player)
        self.assertEqual(player["money"], 140)
        self.assertEqual(player["happiness"], 77)
        self.assertEqual(player["cat_days"], 1)
        player = new_player()
        player["encounter"] = {"type": "cat"}
        self.assertTrue(game.respond_encounter(player, "decline")[0])
        self.assertFalse(player["cat"])

    def test_11_friend_promises(self):
        player = new_player()
        player["encounter"] = {"type": "invite", "friend": "Sophia", "course": "accounting"}
        self.assertFalse(game.respond_encounter(player, "negotiate", "10")[0])
        self.assertTrue(game.respond_encounter(player, "negotiate", "3")[0])
        promise = player["promises"][0]
        self.assertEqual(promise["day"], 3)
        self.assertFalse(game.attend_promise(player, promise["id"])[0])
        player["day"] = 3
        self.assertTrue(game.attend_promise(player, promise["id"])[0])
        self.assertEqual(promise["status"], "kept")
        self.assertEqual(player["relationships"]["Sophia"], 65)
        self.assertEqual(player["courses"]["accounting"]["progress"], 25)
        player["encounter"] = {"type": "invite", "friend": "Alex", "course": "itm"}
        self.assertTrue(game.respond_encounter(player, "accept")[0])
        game.check_promises(player)
        self.assertEqual(player["promises"][-1]["status"], "broken")
        self.assertEqual(player["relationships"]["Alex"], 30)

    def test_12_daily_report(self):
        player = new_player()
        random.seed(12)
        game.next_day(player)
        self.assertEqual(player["day"], 2)
        self.assertEqual(player["hours"], 8)
        self.assertTrue(player["recap_pending"])
        self.assertEqual(len(player["daily_records"]), 1)
        self.assertTrue(player["events"])
        before = json.dumps(player)
        game.next_day(player)
        self.assertEqual(json.dumps(player), before)

    def test_13_save_upgrade(self):
        player = new_player()
        player["relationships"]["Mia"] = player["relationships"].pop("Sophia")
        player["relationships"]["Mia"] = 75
        del player["cat_name"]
        game.upgrade_game(player)
        self.assertEqual(player["relationships"]["Sophia"], 75)
        self.assertEqual(player["cat_name"], "")
        game.validate_game(player)
        player["gpa"] = 9
        with self.assertRaises(OSError):
            game.validate_game(player)

    def test_14_full_game(self):
        # Run five games for every character (30 games in total).
        for avatar in game.CHARACTERS:
            for seed in range(5):
                player = play_game(avatar, seed)
                self.assertTrue(player["finished"])
                self.assertEqual([d["day"] for d in player["daily_records"]], list(range(1, 15)))
                self.assertEqual(player["paid_days"], game.PAYDAYS)
                self.assertTrue(player["cat"])
                self.assertTrue(game.get_ending(player)[0])
                self.assertTrue(game.get_bonus_endings(player))
                self.assertIsInstance(game.get_achievements(player), list)

    def test_15_pandas(self):
        import pandas as pd
        player = play_game("female1", 1)
        records = player["daily_records"]
        df = pd.DataFrame(records)
        self.assertEqual(len(df), 14)
        # Compare Pandas calculations with regular Python calculations.
        for stat in ["gpa", "energy", "happiness"]:
            self.assertAlmostEqual(df[stat].mean(), sum(d[stat] for d in records) / 14)
        for stat in ["study_hours", "wages_paid"]:
            self.assertEqual(df[stat].sum(), sum(d[stat] for d in records))
        self.assertEqual(df["gpa"].max(), max(d["gpa"] for d in records))

    def test_16_charts(self):
        from charts import chart_image, chart_data_uri
        player = play_game("female1", 1)
        content, mime = chart_image(player)
        self.assertEqual(mime, "image/png")
        self.assertTrue(content.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertTrue(chart_data_uri(player).startswith("data:image/png;base64,"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
