"""Bilingual strings."""
STRINGS = {
    "zh": {
        "title": "点格棋 / Dots and Boxes",
        "menu_play": "P) 开始游戏",
        "menu_settings": "S) 设置",
        "menu_scores": "L) 排行榜",
        "menu_help": "H) 帮助",
        "menu_quit": "Q) 退出",
        "prompt_choice": "选择> ",
        "settings_title": "── 设置 ──",
        "settings_lang": "1) 语言: {value}",
        "settings_sound": "2) 音效: {value}",
        "settings_volume": "3) 音量: {value}",
        "settings_size": "4) 棋盘大小: {value}×{value}",
        "settings_back": "B) 返回",
        "scores_title": "── 排行榜 (Top 10) ──",
        "scores_empty": "暂无记录。",
        "scores_row": "{rank:>2}. {name:<10} {score:>5}  result={result}  size={size}",
        "help_title": "── 帮助 ──",
        "help_body": (
            "点格棋:在网格的相邻两点之间画一条边。\n"
            "  谁画第 4 条边封闭一个方格,就占领这个方格,并必须再走一次。\n"
            "  没有方格被封闭时,换对手出招。所有边画完即结束,占格多者胜。\n"
            "输入边的写法:\n"
            "  H R C  画水平边,行 R(0..size),列 C(0..size-1)\n"
            "  V R C  画垂直边,行 R(0..size-1),列 C(0..size)\n"
            "命令: u 撤销, h 提示, r 重置, q 放弃。"
        ),
        "press_enter": "回车继续...",
        "round_start": "── 新一局 ({size}×{size} 共 {boxes} 格) ──",
        "your_turn": "你的回合 (例 H 0 0 / V 0 0,u/h/r/q):",
        "ai_turn": "AI 思考中...",
        "ai_played": "AI 画了 {orient}{r}{c}{extra}{claimed}",
        "extra_label": " (再走一次)",
        "claimed_label": " — 占领 {n} 格",
        "you_claimed": "你占领了 {n} 格!",
        "extra_turn_you": "再走一次!",
        "invalid_format": "格式错误。例:H 0 0 (水平) 或 V 0 0 (垂直)。",
        "illegal_move": "非法移动:{reason}",
        "no_history": "没有可撤销的步骤。",
        "hint_line": "提示:{orient} {r} {c}",
        "reset_done": "已重置当前对局。",
        "win_you": "你赢了!最终 {you} : {ai}",
        "win_ai": "AI 赢了。最终 {you} : {ai}",
        "win_tie": "平局。最终 {you} : {ai}",
        "round_done": "完成!得分 {score}。",
        "save_name": "输入名字保存(回车跳过): ",
        "scores_display": "  A (你)={you}    B (AI)={ai}",
        "on": "开",
        "off": "关",
        "lang_zh": "中文",
        "lang_en": "English",
        "result_win": "胜",
        "result_loss": "负",
        "result_tie": "平",
        "bye": "再见!",
        "unknown": "未知选择。",
    },
    "en": {
        "title": "Dots and Boxes",
        "menu_play": "P) Play",
        "menu_settings": "S) Settings",
        "menu_scores": "L) Leaderboard",
        "menu_help": "H) Help",
        "menu_quit": "Q) Quit",
        "prompt_choice": "Choice> ",
        "settings_title": "-- Settings --",
        "settings_lang": "1) Language: {value}",
        "settings_sound": "2) Sound: {value}",
        "settings_volume": "3) Volume: {value}",
        "settings_size": "4) Board size: {value}x{value}",
        "settings_back": "B) Back",
        "scores_title": "-- Leaderboard (Top 10) --",
        "scores_empty": "No scores yet.",
        "scores_row": "{rank:>2}. {name:<10} {score:>5}  result={result}  size={size}",
        "help_title": "-- Help --",
        "help_body": (
            "Dots and Boxes: draw an edge between two adjacent dots.\n"
            "  Closing a box (drawing its 4th edge) claims it and gives an extra turn.\n"
            "  Otherwise the turn passes. When all edges are drawn, larger box count wins.\n"
            "Edge syntax:\n"
            "  H R C   horizontal edge at row R (0..size), col C (0..size-1)\n"
            "  V R C   vertical edge   at row R (0..size-1), col C (0..size)\n"
            "Commands: u undo, h hint, r reset, q quit."
        ),
        "press_enter": "Press Enter to continue...",
        "round_start": "-- New round ({size}x{size}, {boxes} boxes) --",
        "your_turn": "Your turn (e.g. H 0 0 / V 0 0, u/h/r/q):",
        "ai_turn": "AI thinking...",
        "ai_played": "AI drew {orient}{r}{c}{extra}{claimed}",
        "extra_label": " (extra turn)",
        "claimed_label": " — claimed {n} box(es)",
        "you_claimed": "You claimed {n} box(es)!",
        "extra_turn_you": "Extra turn!",
        "invalid_format": "Bad format. e.g. H 0 0 (horizontal) or V 0 0 (vertical).",
        "illegal_move": "Illegal: {reason}",
        "no_history": "Nothing to undo.",
        "hint_line": "Hint: {orient} {r} {c}",
        "reset_done": "Game reset.",
        "win_you": "You win! Final {you} : {ai}",
        "win_ai": "AI wins. Final {you} : {ai}",
        "win_tie": "Tie. Final {you} : {ai}",
        "round_done": "Score {score}.",
        "save_name": "Enter name to save (blank to skip): ",
        "scores_display": "  A (You)={you}    B (AI)={ai}",
        "on": "On",
        "off": "Off",
        "lang_zh": "Chinese",
        "lang_en": "English",
        "result_win": "WIN",
        "result_loss": "LOSS",
        "result_tie": "TIE",
        "bye": "Bye!",
        "unknown": "Unknown choice.",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    table = STRINGS.get(lang, STRINGS["en"])
    val = table.get(key, key)
    if isinstance(val, str) and kwargs:
        try:
            return val.format(**kwargs)
        except (KeyError, IndexError):
            return val
    return val
