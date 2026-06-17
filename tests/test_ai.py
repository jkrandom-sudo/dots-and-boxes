"""Tests for AI."""
import random
import unittest

from board import Board, IllegalMove
from ai import best_move, find_closing_moves, find_safe_moves


class HeuristicsTest(unittest.TestCase):
    def test_no_closing_initially(self):
        b = Board(size=3)
        self.assertEqual(find_closing_moves(b), [])

    def test_finds_closing_move(self):
        b = Board(size=2)
        # Box (0,0) has 3 sides: h00, v00, v01. Need h10 to close.
        b.play(("h", 0, 0))  # 0
        b.play(("v", 0, 0))  # 1
        b.play(("v", 0, 1))  # 0
        # Now player 1 has a closing move: h10
        closing = find_closing_moves(b)
        self.assertIn(("h", 1, 0), closing)

    def test_safe_moves_initially_all(self):
        b = Board(size=3)
        # On empty 3x3, ALL moves are safe (no box has 2 sides yet)
        self.assertEqual(len(find_safe_moves(b)), b.total_edges)

    def test_safe_moves_excludes_unsafe(self):
        b = Board(size=2)
        # Draw h00 and v00 → box (0,0) now has 2 edges. Drawing v01 would make it 3 (gift).
        b.play(("h", 0, 0))
        b.play(("v", 0, 0))
        # Now player 0's turn (player 1 just moved). v01 would be unsafe.
        safe = find_safe_moves(b)
        self.assertNotIn(("v", 0, 1), safe)
        self.assertNotIn(("h", 1, 0), safe)


class BestMoveTest(unittest.TestCase):
    def test_returns_legal(self):
        b = Board(size=3)
        e = best_move(b, rng=random.Random(0))
        self.assertIn(e, b.legal_moves())

    def test_no_moves_raises(self):
        b = Board(size=2)
        for e in b.all_edges():
            if not b.is_game_over():
                b.play(e)
        with self.assertRaises(IllegalMove):
            best_move(b)

    def test_takes_closing_move(self):
        b = Board(size=2)
        b.play(("h", 0, 0))
        b.play(("v", 0, 0))
        b.play(("v", 0, 1))
        # Player 1 to move; should close box (0,0) with h10
        e = best_move(b, rng=random.Random(0))
        self.assertEqual(e, ("h", 1, 0))

    def test_self_play_fills_board(self):
        b = Board(size=2)
        moves = 0
        rng = random.Random(7)
        while not b.is_game_over() and moves < 50:
            e = best_move(b, rng=rng)
            b.play(e)
            moves += 1
        self.assertTrue(b.is_game_over())
        self.assertEqual(b.scores[0] + b.scores[1], 4)


if __name__ == "__main__":
    unittest.main()
