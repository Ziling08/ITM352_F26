# Final Week Survival | ITM 352 F26 Assignment 4
# Ziyan He and Ziling He
# Automated tests for the NPC and friendship system.
# AI helped write tests for the new NPC system.
import json
import os
import sys
import unittest
from unittest.mock import patch, Mock
from types import SimpleNamespace, ModuleType

# Tests do not use real API requests or player saves.
os.environ["NPC_AI_ENABLED"] = "0"
import game
from npc import npc_reply


def player():
    return game.new_game({"name": "Test", "avatar": "female1"})


def invite(p, friend="Sophia"):
    p["encounter"] = {"type": "invite", "friend": friend, "course": game.FRIENDS[friend]}


class NPCTests(unittest.TestCase):
    def test_decline_and_memory(self):
        p = player()
        invite(p)
        self.assertTrue(game.respond_encounter(p, "decline", reason="I'm tired")[0])
        self.assertEqual(p["relationships"]["Sophia"], 45)
        self.assertIsNone(p["encounter"])
        self.assertEqual(len(p["npc_history"]["Sophia"]), 1)
        for i in range(5):
            npc_reply(p, "Sophia", str(i), "Okay")
        self.assertEqual(len(p["npc_history"]["Sophia"]), 3)
        self.assertEqual(p["npc_history"]["Alex"], [])
        game.validate_game(json.loads(json.dumps(p)))

    def test_deadline_rejection_and_retry(self):
        p = player()
        p["day"] = 5
        invite(p)
        self.assertTrue(game.respond_encounter(p, "negotiate", "7")[0])
        self.assertEqual(p["promises"], [])
        self.assertIn("deadline", p["encounter"]["decision"])
        self.assertTrue(game.respond_encounter(p, "negotiate", "6")[0])
        self.assertEqual(p["promises"][0]["day"], 6)
        self.assertIsNone(p["encounter"])

    def test_low_friendship_rejects_late_date(self):
        p = player()
        p["relationships"]["Alex"] = 20
        invite(p, "Alex")
        game.respond_encounter(p, "negotiate", "3")
        self.assertEqual(p["promises"], [])
        self.assertIsNotNone(p["encounter"])

    def test_no_bonus_below_60(self):
        p = player()
        with patch("game.random.random", return_value=0):
            self.assertIsNone(game.friend_bonus(p))

    def test_reward_probabilities(self):
        p = player()
        p["relationships"]["Sophia"] = 60
        with patch("game.random.random", return_value=0.30):
            self.assertIsNone(game.friend_bonus(p))
            p["relationships"]["Sophia"] = 80
            self.assertIsNotNone(game.friend_bonus(p))

    def test_each_friend_reward(self):
        for friend, stat, amount in [("Sophia", "gpa", .05), ("Alex", "energy", 10), ("Jamie", "happiness", 15)]:
            p = player()
            p["gpa"] = 3.0
            p["energy"] = 50
            p["happiness"] = 50
            p["relationships"][friend] = 80
            before = p[stat]
            with patch("game.random.random", return_value=0):
                event = game.friend_bonus(p)
            self.assertEqual(p["courses"][game.FRIENDS[friend]]["progress"], 10)
            self.assertAlmostEqual(p[stat], before + amount)
            self.assertEqual(event["tone"], "positive")

    def test_reward_finishes_assignment_once(self):
        p = player()
        p["gpa"] = 3.0
        p["relationships"]["Sophia"] = 80
        course = p["courses"]["accounting"]
        course["progress"] = course["target"] - 5
        with patch("game.random.random", return_value=0):
            event = game.friend_bonus(p)
        self.assertEqual(course["assignment_status"], "completed")
        self.assertAlmostEqual(p["gpa"], 3.13)
        self.assertIn("assignment completed", event["message"])
        self.assertEqual(game.complete_assignment(p, course), "")

    def test_only_one_friend_help_per_day(self):
        p = player()
        for friend in game.FRIENDS:
            p["relationships"][friend] = 100
        with patch("game.random.random", return_value=0):
            game.next_day(p)
        events = [event for event in p["events"] if event["name"].endswith(" helped you")]
        self.assertEqual(len(events), 1)
        self.assertEqual(p["daily_records"][0]["events"], p["events"])

    def test_old_save(self):
        p = player()
        del p["npc_history"]
        game.upgrade_game(p)
        self.assertEqual(p["npc_history"], {friend: [] for friend in game.FRIENDS})
        game.validate_game(p)

    def test_mock_api_and_fallback(self):
        p = player()
        # This test uses a fake API response, not a real network call.
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "fake-test-key", "NPC_AI_ENABLED": "1"}):
            fake_openai = ModuleType("openai")
            fake_openai.OpenAI = Mock()
            fake_dotenv = ModuleType("dotenv")
            fake_dotenv.load_dotenv = Mock()
            with patch.dict(sys.modules, {"openai": fake_openai, "dotenv": fake_dotenv}):
                mock_client = fake_openai.OpenAI
                create = mock_client.return_value.chat.completions.create
                create.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="See you tomorrow!"))])
                result = npc_reply(p, "Alex", "Agree to study tomorrow.", "Okay", "Busy today")
                self.assertEqual(result, "See you tomorrow!")
                messages = create.call_args.kwargs["messages"]
                self.assertEqual(messages[0]["role"], "system")
                self.assertEqual(messages[-1]["role"], "user")
                self.assertIn("Busy today", messages[-1]["content"])
                create.side_effect = RuntimeError("Network unavailable")
                self.assertEqual(npc_reply(p, "Alex", "Thank the player.", "Thanks!"), "Thanks!")
                messages = create.call_args.kwargs["messages"]
                self.assertTrue(any(m["role"] == "assistant" for m in messages))


if __name__ == "__main__":
    unittest.main(verbosity=2)
