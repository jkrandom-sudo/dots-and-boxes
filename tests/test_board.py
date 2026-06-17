"""Tests for board state and rules."""
import unittest

from board import Board, IllegalMove, edge_boxes, box_edges


class HelpersTest(unittest.TestCase):
    def test_box_edges(self):
        edges = box_edges(0, 0)
        self.assertEqual(set(edges), {("h", 0, 0), ("h", 1, 0), ("v", 0, 0), ("v", 0, 1)})

    def test_edge_boxes_h_top(self):
        # h edge at row 0, col 0 — only box below
        self.assertEqual(edge_boxes(("h", 0, 0), 3), [(0, 0)])

    def test_edge_boxes_h_bottom(self):
        # h edge at row size, col 0 — only box above
        self.assertEqual(edge_boxes(("h", 3, 0), 3), [(2, 0)])

    def test_edge_boxes_h_middle(self):
        self.assertEqual(set(edge_boxes(("h", 1, 0), 3)), {(0, 0), (1, 0)})

    def test_edge_boxes_v_left_right(self):
        self.assertEqual(edge_boxes(("v", 0, 0), 3), [(0, 0)])
        self.assertEqual(edge_boxes(("v", 0, 3), 3), [(0, 2)])
        self.assertEqual(set(edge_boxes(("v", 0, 1), 3)), {(0, 0), (0, 1)})


class BoardSetupTest(unittest.TestCase):
    def test_initial(self):
        b = Board(size=3)
        self.assertEqual(b.size, 3)
        self.assertEqual(b.scores, [0, 0])
        self.assertEqual(b.current_player, 0)
        self.assertFalse(b.is_game_over())
        self.assertEqual(len(b.legal_moves()), b.total_edges)
        self.assertEqual(b.total_boxes, 9)
        self.assertEqual(b.total_edges, 24)  # 2*3*4

    def test_size_2(self):
        b = Board(size=2)
        self.assertEqual(b.total_boxes, 4)
        self.assertEqual(b.total_edges, 12)  # 2*2*3

    def test_too_small(self):
        with self.assertRaises(ValueError):
            Board(size=1)

    def test_clone_independent(self):
        b = Board(size=3)
        b.play(("h", 0, 0))
        c = b.clone()
        b.play(("h", 0, 1))
        self.assertNotIn(("h", 0, 1), c.edges)
        self.assertIn(("h", 0, 0), c.edges)


class PlayTest(unittest.TestCase):
    def test_simple_edge(self):
        b = Board(size=3)
        info = b.play(("h", 0, 0))
        self.assertIn(("h", 0, 0), b.edges)
        self.assertEqual(info["claimed"], 0)
        self.assertFalse(info["extra_turn"])
        self.assertEqual(b.current_player, 1)  # turn switched

    def test_invalid_orient(self):
        b = Board(size=3)
        with self.assertRaises(IllegalMove):
            b.play(("x", 0, 0))

    def test_out_of_range(self):
        b = Board(size=3)
        with self.assertRaises(IllegalMove):
            b.play(("h", 99, 0))
        with self.assertRaises(IllegalMove):
            b.play(("v", 0, 99))

    def test_duplicate(self):
        b = Board(size=3)
        b.play(("h", 0, 0))
        with self.assertRaises(IllegalMove):
            b.play(("h", 0, 0))

    def test_close_box_extra_turn(self):
        b = Board(size=2)
        # Close box (0,0): edges h00, h10, v00, v01
        b.play(("h", 0, 0))  # player 0
        b.play(("v", 0, 0))  # player 1
        b.play(("v", 0, 1))  # player 0
        # box (0,0) has 3 sides: h00, v00, v01. 4th = h10.
        info = b.play(("h", 1, 0))  # player 1 closes
        self.assertEqual(info["claimed"], 1)
        self.assertTrue(info["extra_turn"])
        self.assertEqual(b.box_owner[0][0], 1)
        self.assertEqual(b.scores, [0, 1])
        self.assertEqual(b.current_player, 1)  # extra turn

    def test_double_close(self):
        # One edge closes 2 boxes simultaneously
        b = Board(size=2)
        # Set up: (0,0) needs h10, (1,0) also needs h10 — its top is h10 too!
        # Box (0,0): edges h00, h10, v00, v01.
        # Box (1,0): edges h10, h20, v10, v11.
        # If we draw h00, v00, v01, h20, v10, v11 then h10 closes both
        for e in [("h", 0, 0), ("v", 0, 0), ("v", 0, 1),
                  ("h", 2, 0), ("v", 1, 0), ("v", 1, 1)]:
            b.play(e)
        info = b.play(("h", 1, 0))
        self.assertEqual(info["claimed"], 2)

    def test_undo(self):
        b = Board(size=3)
        b.play(("h", 0, 0))
        self.assertTrue(b.undo())
        self.assertEqual(b.edges, set())
        self.assertEqual(b.current_player, 0)

    def test_undo_empty(self):
        b = Board(size=3)
        self.assertFalse(b.undo())

    def test_undo_restores_score(self):
        b = Board(size=2)
        # Get into state where player 0 closes a box
        b.play(("h", 0, 0))   # 0
        b.play(("v", 0, 0))   # 1
        b.play(("v", 0, 1))   # 0
        b.play(("h", 1, 0))   # 1 closes (0,0)
        before_scores = list(b.scores)
        before_owner = b.box_owner[0][0]
        self.assertEqual(before_scores, [0, 1])
        b.undo()
        self.assertEqual(b.scores, [0, 0])
        self.assertEqual(b.box_owner[0][0], -1)

    def test_reset(self):
        b = Board(size=3)
        b.play(("h", 0, 0))
        b.reset()
        self.assertEqual(b.edges, set())
        self.assertEqual(b.scores, [0, 0])
        self.assertEqual(b.current_player, 0)
        self.assertEqual(b.history, [])


class GameOverTest(unittest.TestCase):
    def test_full_play_2x2(self):
        b = Board(size=2)
        for e in b.all_edges():
            if not b.is_game_over():
                b.play(e)
        self.assertTrue(b.is_game_over())
        self.assertEqual(b.scores[0] + b.scores[1], 4)

    def test_winner(self):
        b = Board(size=2)
        b.scores = [3, 1]
        self.assertEqual(b.winner(), 0)
        b.scores = [1, 3]
        self.assertEqual(b.winner(), 1)
        b.scores = [2, 2]
        self.assertIsNone(b.winner())


class RenderTest(unittest.TestCase):
    def test_render_contains_dots(self):
        b = Board(size=3)
        out = b.render_text()
        self.assertIn("·", out)

    def test_render_after_edge(self):
        b = Board(size=3)
        b.play(("h", 0, 0))
        out = b.render_text()
        self.assertIn("---", out)


if __name__ == "__main__":
    unittest.main()
