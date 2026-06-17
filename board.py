"""Dots and Boxes board state.

Grid of dots arranged size+1 by size+1 (default 4×4 dots → 3×3 = 9 boxes).
Players alternate drawing edges. Closing a box (4th edge) claims it AND grants
an extra turn. Game ends when all edges drawn. Larger box count wins.

Edges are addressed as (orient, row, col):
  - 'h': horizontal edge between dot (row, col) and (row, col+1)
         row in 0..size, col in 0..size-1   → (size+1) * size horizontal edges
  - 'v': vertical edge between dot (row, col) and (row+1, col)
         row in 0..size-1, col in 0..size   → size * (size+1) vertical edges

A box at (br, bc) for br,bc in 0..size-1 has 4 edges:
  top    = ('h', br,   bc)
  bottom = ('h', br+1, bc)
  left   = ('v', br,   bc)
  right  = ('v', br,   bc+1)
"""
from typing import List, Optional, Set, Tuple


Edge = Tuple[str, int, int]


class IllegalMove(Exception):
    pass


def box_edges(br: int, bc: int) -> Tuple[Edge, Edge, Edge, Edge]:
    return (
        ("h", br, bc),
        ("h", br + 1, bc),
        ("v", br, bc),
        ("v", br, bc + 1),
    )


def edge_boxes(edge: Edge, size: int) -> List[Tuple[int, int]]:
    """Return the (up to 2) boxes adjacent to `edge` within `size`×`size` boxes grid."""
    o, r, c = edge
    out = []
    if o == "h":
        # box above: (r-1, c) if r>0
        if r > 0:
            out.append((r - 1, c))
        if r < size:
            out.append((r, c))
    else:  # v
        if c > 0:
            out.append((r, c - 1))
        if c < size:
            out.append((r, c))
    return out


class Board:
    def __init__(self, size: int = 3):
        if size < 2:
            raise ValueError("size must be >= 2")
        self.size = size  # number of boxes per side; dots are size+1 per side
        self.edges: Set[Edge] = set()  # drawn edges
        # box_owner[br][bc] = -1 (unclaimed), 0, or 1
        self.box_owner: List[List[int]] = [[-1] * size for _ in range(size)]
        self.scores: List[int] = [0, 0]
        self.current_player: int = 0
        self.last_extra: bool = False
        self.history: List[Tuple] = []

    @property
    def total_edges(self) -> int:
        # h: (size+1) * size,  v: size * (size+1)  → 2*size*(size+1)
        return 2 * self.size * (self.size + 1)

    @property
    def total_boxes(self) -> int:
        return self.size * self.size

    def reset(self) -> None:
        self.edges.clear()
        for r in range(self.size):
            for c in range(self.size):
                self.box_owner[r][c] = -1
        self.scores = [0, 0]
        self.current_player = 0
        self.last_extra = False
        self.history = []

    def all_edges(self) -> List[Edge]:
        out = []
        for r in range(self.size + 1):
            for c in range(self.size):
                out.append(("h", r, c))
        for r in range(self.size):
            for c in range(self.size + 1):
                out.append(("v", r, c))
        return out

    def legal_moves(self) -> List[Edge]:
        return [e for e in self.all_edges() if e not in self.edges]

    def is_game_over(self) -> bool:
        return len(self.edges) == self.total_edges

    def winner(self) -> Optional[int]:
        if self.scores[0] > self.scores[1]:
            return 0
        if self.scores[1] > self.scores[0]:
            return 1
        return None

    def _box_complete(self, br: int, bc: int) -> bool:
        return all(e in self.edges for e in box_edges(br, bc))

    def play(self, edge: Edge) -> dict:
        """Draw `edge`. Returns {claimed: int, extra_turn: bool, game_over: bool}.
        Raises IllegalMove for unknown / already-drawn edges."""
        self._validate_edge(edge)
        if edge in self.edges:
            raise IllegalMove("edge already drawn")
        snapshot = (
            set(self.edges),
            [row[:] for row in self.box_owner],
            list(self.scores),
            self.current_player,
        )
        self.edges.add(edge)
        claimed = 0
        for (br, bc) in edge_boxes(edge, self.size):
            if self.box_owner[br][bc] == -1 and self._box_complete(br, bc):
                self.box_owner[br][bc] = self.current_player
                self.scores[self.current_player] += 1
                claimed += 1
        extra_turn = claimed > 0
        self.last_extra = extra_turn
        self.history.append(snapshot)
        if not extra_turn:
            self.current_player = 1 - self.current_player
        return {
            "claimed": claimed,
            "extra_turn": extra_turn,
            "game_over": self.is_game_over(),
        }

    def _validate_edge(self, edge: Edge) -> None:
        try:
            o, r, c = edge
        except (TypeError, ValueError):
            raise IllegalMove(f"bad edge {edge!r}")
        if o == "h":
            if not (0 <= r <= self.size and 0 <= c < self.size):
                raise IllegalMove(f"horizontal edge {edge!r} out of range")
        elif o == "v":
            if not (0 <= r < self.size and 0 <= c <= self.size):
                raise IllegalMove(f"vertical edge {edge!r} out of range")
        else:
            raise IllegalMove(f"unknown orientation {o!r}")

    def undo(self) -> bool:
        if not self.history:
            return False
        edges, owners, scores, player = self.history.pop()
        self.edges = edges
        self.box_owner = owners
        self.scores = scores
        self.current_player = player
        self.last_extra = False
        return True

    def edges_around_box(self, br: int, bc: int) -> int:
        """How many edges of box (br,bc) are already drawn (0..4)."""
        return sum(1 for e in box_edges(br, bc) if e in self.edges)

    def render_text(self) -> str:
        n = self.size
        lines = []
        for r in range(n + 1):
            # dots row
            row_parts = []
            for c in range(n):
                row_parts.append("·")
                row_parts.append("---" if ("h", r, c) in self.edges else "   ")
            row_parts.append("·")
            lines.append("".join(row_parts))
            if r < n:
                # vertical edges + box owners
                row_parts = []
                for c in range(n):
                    row_parts.append("|" if ("v", r, c) in self.edges else " ")
                    own = self.box_owner[r][c]
                    label = " A " if own == 0 else (" B " if own == 1 else "   ")
                    row_parts.append(label)
                row_parts.append("|" if ("v", r, n) in self.edges else " ")
                lines.append("".join(row_parts))
        return "\n".join(lines)

    def state_tuple(self) -> Tuple:
        return (
            tuple(sorted(self.edges)),
            tuple(tuple(row) for row in self.box_owner),
            tuple(self.scores),
            self.current_player,
        )

    def clone(self) -> "Board":
        b = Board(self.size)
        b.edges = set(self.edges)
        b.box_owner = [row[:] for row in self.box_owner]
        b.scores = list(self.scores)
        b.current_player = self.current_player
        b.last_extra = self.last_extra
        return b
