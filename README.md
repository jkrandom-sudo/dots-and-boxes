# 点格棋 / Dots and Boxes

A pure-Python (stdlib only) console implementation of the classic pen-and-paper
game **Dots and Boxes**. Play against a heuristic AI on a configurable grid (2×2
to 6×6 boxes), with bilingual UI (中文 / English), persistent settings, top-10
leaderboard, optimal-move hint, undo/reset, and minimal terminal-bell SFX.

> Goal: claim more boxes than the AI by drawing the 4th edge of each box.

## Rules

- Players alternate drawing an edge between two adjacent dots.
- Closing a box (drawing its 4th edge) **claims** it and grants an **extra turn**.
- A single edge may close two boxes at once (when it sits between them).
- When all edges are drawn, the player with more claimed boxes wins.

## Features

- Configurable board size: 2×2 (4 boxes) up to 6×6 (36 boxes)
- Heuristic AI: closes available boxes, plays safe moves, sacrifices smallest chain
- Optimal-move hint
- Undo (rolls back through AI moves to your turn), reset, quit
- Bilingual: 中文 / English (toggle in Settings → 1)
- Persistent settings  → `~/.dotsandboxes_settings.json`
- Persistent top-10 leaderboard → `~/.dotsandboxes_scores.json`
- Sound on/off + 4-level volume (terminal bell `\a`)
- Pure Python 3 stdlib — no third-party packages

## Quickstart

```bash
git clone https://github.com/jkrandom-sudo/dots-and-boxes.git
cd dots-and-boxes
python3 game.py
```

## In-game commands

At your turn prompt:

| Input             | Effect                                              |
|-------------------|-----------------------------------------------------|
| `H R C`           | Draw horizontal edge at row R, col C                |
| `V R C`           | Draw vertical edge at row R, col C                  |
| `H00`, `V12`      | Compact form (no spaces)                            |
| `u`               | Undo (back to your turn)                            |
| `h`               | Hint — show recommended edge                        |
| `r`               | Reset current game                                  |
| `q`               | Abandon round, return to menu                       |

### Edge coordinates

For a `size×size` board:
- **Horizontal edges** `H R C`:  row `R` ∈ `[0, size]`,  col `C` ∈ `[0, size-1]`
- **Vertical edges** `V R C`:    row `R` ∈ `[0, size-1]`, col `C` ∈ `[0, size]`

```
   c=0  c=1  c=2
   ___  ___  ___       ← H edges at row 0
r=0|  |   |   |
   ---  ---  ---       ← H edges at row 1
r=1|  |   |   |
   ---  ---  ---       ← H edges at row 2
r=2|  |   |   |
   ---  ---  ---       ← H edges at row 3 (= size)
   ↑   ↑   ↑   ↑
   c=0 c=1 c=2 c=3     ← V edges (cols 0..size)
```

## Scoring

```
score = base + (you − ai) × 5 + size × 10     (clamped to ≥ 0)
   where base = 100 (win) / 30 (tie) / 0 (loss)
```

## Project layout

```
dots-and-boxes/
├── game.py            # menu + round loop + parse_edge
├── board.py           # Board class (state, edges, claims, render)
├── ai.py              # heuristic move selection
├── i18n.py            # zh / en strings + t() helper
├── settings.py        # JSON settings persistence
├── score.py           # JSON leaderboard persistence
├── sound.py           # terminal-bell SFX
├── tests/
│   ├── test_board.py
│   ├── test_ai.py
│   ├── test_modules.py
│   ├── test_game.py
│   └── run_tests.py
└── README.md
```

## Running tests

```bash
python3 tests/run_tests.py
```

87 tests cover edge validation, box closing, double-claim, undo/reset, AI
heuristics (closing detection / safe-move filter / chain sacrifice), settings/
score persistence, sound, i18n fallbacks, and the menu / round loop flow via
a scripted-input helper.

## License

MIT
