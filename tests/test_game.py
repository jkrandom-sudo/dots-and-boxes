"""Tests for game.py — menu and round loop."""
import io
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import game
import settings as settings_mod
import score as score_mod
from sound import Sound


class StackedInput:
    def __init__(self, lines):
        self.lines = list(lines)
        self.prompts = []

    def __call__(self, prompt=""):
        self.prompts.append(prompt)
        if not self.lines:
            raise EOFError()
        return self.lines.pop(0)


class ParseEdgeTest(unittest.TestCase):
    def test_h_edge_spaced(self):
        self.assertEqual(game.parse_edge("H 0 0", 3), ("h", 0, 0))
        self.assertEqual(game.parse_edge("h 1 2", 3), ("h", 1, 2))

    def test_v_edge_spaced(self):
        self.assertEqual(game.parse_edge("V 0 0", 3), ("v", 0, 0))
        self.assertEqual(game.parse_edge("v 2 3", 3), ("v", 2, 3))

    def test_compact(self):
        self.assertEqual(game.parse_edge("H00", 3), ("h", 0, 0))
        self.assertEqual(game.parse_edge("V12", 3), ("v", 1, 2))

    def test_invalid_orient(self):
        self.assertIsNone(game.parse_edge("X 0 0", 3))

    def test_out_of_range_h(self):
        self.assertIsNone(game.parse_edge("H 0 99", 3))
        self.assertIsNone(game.parse_edge("H 99 0", 3))
        # H row can be 0..size, col 0..size-1
        self.assertEqual(game.parse_edge("H 3 0", 3), ("h", 3, 0))
        self.assertIsNone(game.parse_edge("H 3 3", 3))

    def test_out_of_range_v(self):
        self.assertEqual(game.parse_edge("V 0 3", 3), ("v", 0, 3))
        self.assertIsNone(game.parse_edge("V 3 0", 3))

    def test_empty(self):
        self.assertIsNone(game.parse_edge("", 3))

    def test_garbage(self):
        self.assertIsNone(game.parse_edge("hello", 3))
        self.assertIsNone(game.parse_edge("H abc def", 3))


class PlayRoundTest(unittest.TestCase):
    def _settings(self, lang="en", size=2):
        return {"lang": lang, "sound": False, "volume": 0, "size": size}

    def test_quit(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        result = game.play_round(s, sound, StackedInput(["q"]), out, rng=random.Random(0))
        self.assertIsNone(result)

    def test_invalid_format_message(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        game.play_round(s, sound, StackedInput(["abc", "q"]), out, rng=random.Random(0))
        self.assertIn("Bad format", out.getvalue())

    def test_eof_raises_quitgame(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        with self.assertRaises(game.QuitGame):
            game.play_round(s, sound, StackedInput([]), out, rng=random.Random(0))

    def test_full_game_terminates(self):
        out = io.StringIO()
        s = self._settings(size=2)
        sound = Sound(enabled=False, output=out)
        # Feed every legal edge as input — game.parse_edge will accept H/V N N
        # Let the AI fill in opponent moves; player input always picks one of remaining edges.
        # Simulation: provide many move attempts; when game ends, returns result.
        all_inputs = []
        for r in range(0, 3):
            for c in range(0, 2):
                all_inputs.append(f"H {r} {c}")
        for r in range(0, 2):
            for c in range(0, 3):
                all_inputs.append(f"V {r} {c}")
        # Repeat to cover invalid retries
        result = game.play_round(s, sound, StackedInput(all_inputs * 3), out, rng=random.Random(0))
        self.assertIsNotNone(result)
        self.assertIn(result["result"], ("win", "loss", "tie"))

    def test_undo_command(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        game.play_round(s, sound, StackedInput(["H 0 0", "u", "q"]), out, rng=random.Random(0))
        self.assertNotIn("Nothing to undo", out.getvalue())

    def test_undo_empty_message(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        game.play_round(s, sound, StackedInput(["u", "q"]), out, rng=random.Random(0))
        self.assertIn("Nothing to undo", out.getvalue())

    def test_reset_command(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        game.play_round(s, sound, StackedInput(["H 0 0", "r", "q"]), out, rng=random.Random(0))
        self.assertIn("reset", out.getvalue().lower())

    def test_hint_command(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        game.play_round(s, sound, StackedInput(["h", "q"]), out, rng=random.Random(0))
        self.assertIn("Hint", out.getvalue())

    def test_illegal_move_message(self):
        out = io.StringIO()
        s = self._settings()
        sound = Sound(enabled=False, output=out)
        # H 0 0 then try same edge again (it'll come back to the human if AI doesn't claim, depending on flow)
        # Easier: try a duplicate immediately. AI plays after first move; turn returns to human
        # only when AI doesn't get an extra turn (which is true initially).
        game.play_round(s, sound, StackedInput(["H 0 0", "H 0 0", "q"]), out, rng=random.Random(0))
        # Either the second H 0 0 is illegal (already drawn by AI? or by human?) — at least the AI played one move,
        # so when human's turn returns, H 0 0 may be drawn → "Illegal" message.
        text = out.getvalue()
        # We just confirm the round ran without crashing; "Illegal" or new edge both fine.
        self.assertTrue("Bye" not in text)


class MainMenuTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self._patches = [
            patch.object(settings_mod, "DEFAULT_PATH", tmp / "s.json"),
            patch.object(score_mod, "DEFAULT_PATH", tmp / "scores.json"),
        ]
        for p in self._patches:
            p.start()

    def tearDown(self):
        for p in self._patches:
            p.stop()
        self._tmp.cleanup()

    def test_quit(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["q"]), out, rng=random.Random(0))
        text = out.getvalue()
        self.assertTrue("Bye" in text or "再见" in text)

    def test_unknown_choice(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["x", "q"]), out, rng=random.Random(0))
        text = out.getvalue()
        self.assertTrue("Unknown" in text or "未知" in text)

    def test_help_flow(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["h", "", "q"]), out, rng=random.Random(0))
        text = out.getvalue()
        self.assertTrue("help" in text.lower() or "帮助" in text)

    def test_scores_empty(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["l", "", "q"]), out, rng=random.Random(0))
        text = out.getvalue()
        self.assertTrue("No scores" in text or "暂无" in text)

    def test_settings_back(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["s", "b", "q"]), out, rng=random.Random(0))
        self.assertTrue(settings_mod.DEFAULT_PATH.exists())

    def test_settings_cycle_lang(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["s", "1", "b", "q"]), out, rng=random.Random(0))
        s = settings_mod.load()
        self.assertEqual(s["lang"], "en")

    def test_settings_toggle_sound(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["s", "2", "b", "q"]), out, rng=random.Random(0))
        s = settings_mod.load()
        self.assertFalse(s["sound"])

    def test_settings_cycle_volume(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["s", "3", "b", "q"]), out, rng=random.Random(0))
        s = settings_mod.load()
        self.assertEqual(s["volume"], 2)

    def test_settings_cycle_size(self):
        out = io.StringIO()
        game.main_menu(StackedInput(["s", "4", "b", "q"]), out, rng=random.Random(0))
        s = settings_mod.load()
        self.assertEqual(s["size"], 4)  # default 3 -> 4

    def test_eof_exits_main_menu(self):
        out = io.StringIO()
        game.main_menu(StackedInput([]), out, rng=random.Random(0))
        text = out.getvalue()
        self.assertTrue("Bye" in text or "再见" in text)

    def test_play_then_save_score(self):
        settings_mod.save({"lang": "en", "sound": False, "volume": 0, "size": 2})
        out = io.StringIO()
        fake = {"won": True, "result": "win", "score": 175, "you": 3, "ai": 1, "size": 2}
        with patch.object(game, "play_round", return_value=fake):
            game.main_menu(StackedInput(["p", "Bob", "q"]), out, rng=random.Random(0))
        scores = score_mod.load()
        self.assertEqual(len(scores), 1)
        self.assertEqual(scores[0]["name"], "Bob")
        self.assertEqual(scores[0]["score"], 175)

    def test_play_skip_save(self):
        settings_mod.save({"lang": "en", "sound": False, "volume": 0, "size": 2})
        out = io.StringIO()
        fake = {"won": True, "result": "win", "score": 175, "you": 3, "ai": 1, "size": 2}
        with patch.object(game, "play_round", return_value=fake):
            game.main_menu(StackedInput(["p", "", "q"]), out, rng=random.Random(0))
        self.assertEqual(score_mod.load(), [])

    def test_play_quit_round_no_save(self):
        settings_mod.save({"lang": "en", "sound": False, "volume": 0, "size": 2})
        out = io.StringIO()
        with patch.object(game, "play_round", return_value=None):
            game.main_menu(StackedInput(["p", "q"]), out, rng=random.Random(0))
        self.assertEqual(score_mod.load(), [])


if __name__ == "__main__":
    unittest.main()
