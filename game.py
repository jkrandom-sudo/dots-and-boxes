"""Dots and Boxes — TUI menu + round loop."""
import random
import sys
from typing import Callable, Optional

from board import Board, IllegalMove
from ai import best_move
from i18n import t
import score as score_mod
import settings as settings_mod
from sound import Sound


HUMAN = 0
AI = 1


class QuitGame(Exception):
    pass


def write(output, *parts) -> None:
    for p in parts:
        output.write(str(p))
    output.write("\n")
    output.flush()


def parse_edge(text: str, size: int):
    """Parse 'H 0 0' or 'V 0 0' (also 'h00') into (orient, r, c). Returns None if invalid."""
    if not text:
        return None
    s = text.strip().upper().replace(",", " ")
    # tolerate compact forms like H00 or H 0 0
    if len(s) >= 3 and s[0] in ("H", "V") and " " not in s:
        try:
            o = s[0]
            r = int(s[1])
            c = int(s[2:])
        except ValueError:
            return None
    else:
        parts = s.split()
        if len(parts) != 3:
            return None
        o = parts[0]
        if o not in ("H", "V"):
            return None
        try:
            r = int(parts[1])
            c = int(parts[2])
        except ValueError:
            return None
    o_lower = "h" if o == "H" else "v"
    if o_lower == "h":
        if not (0 <= r <= size and 0 <= c < size):
            return None
    else:
        if not (0 <= r < size and 0 <= c <= size):
            return None
    return (o_lower, r, c)


def show_board(output, board: Board, lang: str) -> None:
    write(output, board.render_text())
    write(output, t(lang, "scores_display", you=board.scores[0], ai=board.scores[1]))


def play_round(
    settings: dict,
    sound: Sound,
    input_func: Callable[[str], str],
    output,
    rng: Optional[random.Random] = None,
) -> Optional[dict]:
    rng = rng or random.Random()
    lang = settings["lang"]
    size = settings["size"]
    board = Board(size=size)
    write(output, t(lang, "round_start", size=size, boxes=size * size))

    while not board.is_game_over():
        show_board(output, board, lang)
        if board.current_player == HUMAN:
            try:
                raw = input_func(t(lang, "your_turn") + " ").strip()
            except (EOFError, KeyboardInterrupt):
                raise QuitGame()
            if not raw:
                continue
            cmd = raw.lower()
            if cmd == "q":
                return None
            if cmd == "r":
                board.reset()
                sound.reset()
                write(output, t(lang, "reset_done"))
                continue
            if cmd == "u":
                if not board.history:
                    write(output, t(lang, "no_history"))
                    continue
                # Undo until it's HUMAN's turn again
                board.undo()
                while board.history and board.current_player != HUMAN:
                    board.undo()
                sound.undo()
                continue
            if cmd == "h":
                e = best_move(board, rng=rng)
                sound.hint()
                write(output, t(lang, "hint_line", orient=e[0].upper(), r=e[1], c=e[2]))
                continue
            edge = parse_edge(raw, size)
            if edge is None:
                write(output, t(lang, "invalid_format"))
                continue
            try:
                info = board.play(edge)
            except IllegalMove as e:
                write(output, t(lang, "illegal_move", reason=str(e)))
                continue
            sound.click()
            if info["claimed"] > 0:
                sound.claim()
                write(output, t(lang, "you_claimed", n=info["claimed"]))
            if info["extra_turn"] and not info["game_over"]:
                sound.extra()
                write(output, t(lang, "extra_turn_you"))
        else:
            write(output, t(lang, "ai_turn"))
            try:
                e = best_move(board, rng=rng)
            except IllegalMove:
                break
            info = board.play(e)
            extra = t(lang, "extra_label") if info["extra_turn"] and not info["game_over"] else ""
            claimed = t(lang, "claimed_label", n=info["claimed"]) if info["claimed"] > 0 else ""
            write(output, t(lang, "ai_played",
                            orient=e[0].upper(), r=e[1], c=e[2],
                            extra=extra, claimed=claimed))
            sound.click()

    show_board(output, board, lang)
    you, ai_score = board.scores[0], board.scores[1]
    if you > ai_score:
        write(output, t(lang, "win_you", you=you, ai=ai_score))
        sound.win()
        result = "win"
    elif ai_score > you:
        write(output, t(lang, "win_ai", you=you, ai=ai_score))
        sound.lose()
        result = "loss"
    else:
        write(output, t(lang, "win_tie", you=you, ai=ai_score))
        result = "tie"
    sc = score_mod.compute_score(result, you, ai_score, size)
    write(output, t(lang, "round_done", score=sc))
    return {
        "won": result == "win",
        "result": result,
        "score": sc,
        "you": you,
        "ai": ai_score,
        "size": size,
    }


def show_scores(input_func, output, lang: str) -> None:
    scores = score_mod.load()
    write(output, t(lang, "scores_title"))
    if not scores:
        write(output, t(lang, "scores_empty"))
    else:
        for i, e in enumerate(scores, 1):
            r = e.get("result", "")
            r_label = {"win": t(lang, "result_win"),
                       "loss": t(lang, "result_loss"),
                       "tie": t(lang, "result_tie")}.get(r, r)
            write(output, t(
                lang, "scores_row",
                rank=i,
                name=e.get("name", "?"),
                score=e.get("score", 0),
                result=r_label,
                size=e.get("size", 0),
            ))
    try:
        input_func(t(lang, "press_enter"))
    except (EOFError, KeyboardInterrupt):
        pass


def show_help(input_func, output, lang: str) -> None:
    write(output, t(lang, "help_title"))
    write(output, t(lang, "help_body"))
    try:
        input_func(t(lang, "press_enter"))
    except (EOFError, KeyboardInterrupt):
        pass


def settings_menu(settings: dict, sound: Sound, input_func, output) -> None:
    while True:
        lang = settings["lang"]
        sound_label = t(lang, "on" if settings["sound"] else "off")
        write(output, t(lang, "settings_title"))
        write(output, t(lang, "settings_lang",
                        value=t(lang, "lang_zh") if lang == "zh" else t(lang, "lang_en")))
        write(output, t(lang, "settings_sound", value=sound_label))
        write(output, t(lang, "settings_volume", value=settings["volume"]))
        write(output, t(lang, "settings_size", value=settings["size"]))
        write(output, t(lang, "settings_back"))
        try:
            choice = input_func(t(lang, "prompt_choice")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            return
        if choice == "1":
            settings["lang"] = settings_mod.cycle_lang(settings["lang"])
        elif choice == "2":
            settings["sound"] = not settings["sound"]
            sound.enabled = settings["sound"]
        elif choice == "3":
            settings["volume"] = settings_mod.cycle_volume(settings["volume"])
            sound.volume = settings["volume"]
        elif choice == "4":
            settings["size"] = settings_mod.cycle_size(settings["size"])
        elif choice == "b":
            settings_mod.save(settings)
            return
        else:
            write(output, t(lang, "unknown"))


def main_menu(
    input_func: Callable[[str], str] = input,
    output=sys.stdout,
    rng: Optional[random.Random] = None,
) -> None:
    settings = settings_mod.load()
    sound = Sound(enabled=settings["sound"], volume=settings["volume"], output=output)
    rng = rng or random.Random()

    while True:
        lang = settings["lang"]
        write(output, "")
        write(output, t(lang, "title"))
        write(output, t(lang, "menu_play"))
        write(output, t(lang, "menu_settings"))
        write(output, t(lang, "menu_scores"))
        write(output, t(lang, "menu_help"))
        write(output, t(lang, "menu_quit"))
        try:
            choice = input_func(t(lang, "prompt_choice")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            write(output, t(lang, "bye"))
            return
        if choice == "p":
            try:
                result = play_round(settings, sound, input_func, output, rng=rng)
            except QuitGame:
                write(output, t(lang, "bye"))
                return
            if result is not None:
                try:
                    name = input_func(t(lang, "save_name")).strip()
                except (EOFError, KeyboardInterrupt):
                    name = ""
                if name:
                    scores = score_mod.load()
                    entry = {"name": name[:10], **result}
                    scores = score_mod.add_score(scores, entry)
                    score_mod.save(scores)
        elif choice == "s":
            settings_menu(settings, sound, input_func, output)
        elif choice == "l":
            show_scores(input_func, output, lang)
        elif choice == "h":
            show_help(input_func, output, lang)
        elif choice == "q":
            write(output, t(lang, "bye"))
            return
        else:
            write(output, t(lang, "unknown"))


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print()
