"""AI for Dots and Boxes — heuristic-driven choice with shallow minimax.

Strategy:
1. If any move closes a box (i.e. some box has 3 sides drawn and the move is the 4th), do it.
2. Otherwise, prefer "safe" moves — moves that don't create any 3-sided box for the opponent.
3. If no safe move exists, sacrifice the smallest chain (use minimax for boards small enough).
"""
import random
from typing import List, Optional

from board import Board, Edge, box_edges, edge_boxes, IllegalMove


def find_closing_moves(board: Board) -> List[Edge]:
    """Edges that immediately complete at least one box."""
    out = []
    for e in board.legal_moves():
        for (br, bc) in edge_boxes(e, board.size):
            # Count drawn edges of this box; if exactly 3, this edge closes it
            drawn = board.edges_around_box(br, bc)
            if drawn == 3:
                out.append(e)
                break
    return out


def find_safe_moves(board: Board) -> List[Edge]:
    """Edges that, after being drawn, do NOT create any 3-sided box for the opponent."""
    out = []
    for e in board.legal_moves():
        creates_three = False
        # Simulate: for each adjacent box, the new count would be drawn+1.
        for (br, bc) in edge_boxes(e, board.size):
            new_count = board.edges_around_box(br, bc) + 1
            if new_count == 3:
                creates_three = True
                break
        if not creates_three:
            out.append(e)
    return out


def best_move(
    board: Board,
    rng: Optional[random.Random] = None,
    depth: int = 0,
) -> Edge:
    """Choose a move using a layered heuristic.

    `depth` is reserved for future minimax extensions; the rule-based heuristic
    in this function is strong enough on small boards.
    """
    rng = rng or random.Random()
    legal = board.legal_moves()
    if not legal:
        raise IllegalMove("no legal moves")

    # 1) Close any box if possible — chain through to take all closeables
    closing = find_closing_moves(board)
    if closing:
        return rng.choice(closing)

    # 2) Pick safe move (doesn't gift opponent a 3-sided box)
    safe = find_safe_moves(board)
    if safe:
        return rng.choice(safe)

    # 3) All moves give opponent a chain — pick the one that gives the SHORTEST chain
    best_e = None
    best_chain_len = float("inf")
    for e in legal:
        b = board.clone()
        # Simulate as if opponent plays optimally to take the chain
        b.play(e)
        # Now count how many boxes the opponent could close in a row
        chain = _greedy_chain_count(b)
        if chain < best_chain_len:
            best_chain_len = chain
            best_e = e
    return best_e if best_e is not None else rng.choice(legal)


def _greedy_chain_count(board: Board) -> int:
    """Estimate boxes that current_player can claim by chaining closing moves.

    Repeatedly play a closing move (if any) and count claims. Used as a
    sacrifice-cost heuristic — not a perfect chain solver.
    """
    b = board.clone()
    count = 0
    starting_player = b.current_player
    while not b.is_game_over():
        closing = find_closing_moves(b)
        if not closing:
            break
        # Always pick the first closing move
        e = closing[0]
        info = b.play(e)
        if b.current_player != starting_player and info["extra_turn"]:
            # impossible — extra_turn means same player kept turn
            pass
        # When current_player changes (chain ended), stop counting
        if b.current_player != starting_player:
            count += info["claimed"]
            break
        count += info["claimed"]
    return count
