import math
import os
import sys
from functools import lru_cache

import pygame
from settings import *


CJK_FONT_NAMES = (
    'microsoftyahei', 'simhei', 'simsun', 'notosanscjksc', 'notosanscjk',
    'sourcehansanssc', 'sourcehansanscn', 'wenquanyimicrohei',
    'wenquanyizenhei', 'wqyzenhei', 'droidsansfallback',
    'arphicuming', 'arphicukai', 'arialunicode',
)

# 界面文案（按语言只显示其中一种；key 找不到时原样返回传入字符串）
TEXTS = {
    "zh": {
        "title": "斗兽棋",
        "red_turn": "红方回合",
        "black_turn": "黑方回合",
        "check": "兽穴告急!",
        "panel": "对局面板",
        "score": "比分",
        "begin": "游戏开始",
        "pause": "游戏暂停",
        "red_wins": "红方胜利",
        "black_wins": "黑方胜利",
        "captured": "吃子",
        "moves": "棋谱",
        "press_enter": "按回车或点击播放键开始",
        "den_entered": "直捣兽穴!",
        "eliminated": "全歼对手!",
        "stalemate": "困毙!",
        "restart_hint": "按 R 重开",
        "robot_thinking": "机器人思考中…",
        "robot_on": "人机对弈·AI执",
        "pvp": "双人对弈",
        "red": "红",
        "black": "黑",
        "level_easy": "初级",
        "level_medium": "中级",
        "level_hard": "高级",
        "col_rules": "玩法",
        "col_keys": "按键",
    },
    "en": {
        "title": "Animal Chess",
        "red_turn": "RED TURN",
        "black_turn": "BLACK TURN",
        "check": "DEN!",
        "panel": "PANEL",
        "score": "Score",
        "begin": "GAME BEGIN",
        "pause": "GAME PAUSE",
        "red_wins": "RED WINS",
        "black_wins": "BLACK WINS",
        "captured": "Captured",
        "moves": "Moves",
        "press_enter": "Press Enter or Play to start",
        "den_entered": "Den Entered",
        "eliminated": "Elimination",
        "stalemate": "Stalemate",
        "restart_hint": "Press R to restart",
        "robot_thinking": "AI thinking...",
        "robot_on": "VS AI · AI plays",
        "pvp": "Two Players",
        "red": "RED",
        "black": "BLACK",
        "level_easy": "Easy",
        "level_medium": "Medium",
        "level_hard": "Hard",
        "col_rules": "Rules",
        "col_keys": "Keys",
    },
}

# 玩法与获胜规则（面板左列窄宽显示；英文按宽度自动换行）
RULES_LINES = {
    "zh": [
        "获胜: 走入对方兽穴",
        "或吃光对方所有的兽",
        "大小: 象>狮>虎>豹>狼>狗>猫>鼠",
        "同级可互吃",
        "鼠吃象; 象不能吃鼠",
        "水中鼠不能吃岸上象",
        "只有鼠能下水",
        "狮虎可跳过小河",
        "河中有鼠不能跳",
        "走入对方陷阱的兽",
        "可被对方任意兽吃",
        "不能进自己的兽穴",
    ],
    "en": [
        "Win: enter enemy den or capture all enemies",
        "Elephant > Lion > Tiger > Leopard > Wolf > Dog > Cat > Rat",
        "Eat smaller or equal",
        "Rat eats elephant (not from water)",
        "Elephant can't eat rat",
        "Only rat swims",
        "Lion/tiger jump river (no rat in it)",
        "Enemy trap: eaten by any beast",
        "Own den off-limits",
    ],
}


def _supports_chinese(path):
    try:
        metrics = pygame.font.Font(path, 20).metrics('斗兽棋狮象鼠穴')
    except (OSError, pygame.error):
        return False
    return all(metric is not None for metric in metrics)


# Windows 常见中文字体文件（直接按路径找，不依赖系统字体索引）
_WIN_FONT_FILES = (
    "msyh.ttc", "msyh.ttf", "msyhbd.ttc",          # 微软雅黑
    "simhei.ttf", "simsun.ttc", "simsunb.ttf",     # 黑体 / 宋体
    "simkai.ttf", "simfang.ttf", "Deng.ttf",       # 楷体 / 仿宋 / 等线
)


def _win_font_dir():
    return os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


@lru_cache(maxsize=1)
def _find_cjk_font():
    """找一个支持中文的字体文件路径。

    注意：pygame.font.get_fonts()/match_font() 依赖注册表枚举，
    某些系统注册表里有非字符串的脏数据会直接 TypeError 崩溃，
    所以先按已知文件路径找，系统索引只作为兜底并整体 try 住。
    """
    if sys.platform == "win32":
        font_dir = _win_font_dir()
        for filename in _WIN_FONT_FILES:
            path = os.path.join(font_dir, filename)
            if os.path.isfile(path) and _supports_chinese(path):
                return path

    try:
        installed_fonts = pygame.font.get_fonts()
    except Exception:
        installed_fonts = ()
    for name in CJK_FONT_NAMES + tuple(installed_fonts):
        try:
            path = pygame.font.match_font(name)
        except Exception:
            continue
        if path and _supports_chinese(path):
            return path

    if sys.platform == "win32":
        # 最后兜底：字体目录里任何支持中文的 ttf/ttc
        try:
            for filename in os.listdir(_win_font_dir()):
                if not filename.lower().endswith((".ttf", ".ttc")):
                    continue
                path = os.path.join(_win_font_dir(), filename)
                if _supports_chinese(path):
                    return path
        except OSError:
            pass
    return None


def get_font(size, bold=False):
    path = _find_cjk_font()
    if path:
        font = pygame.font.Font(path, size)
        font.set_bold(bold)
        return font
    return pygame.font.SysFont(None, size, bold=bold)


class UI:
    def __init__(self, width, height, block_size):
        self.width = width
        self.height = height
        self.block_size = block_size
        self.perspective = RED_SIDE
        self.lang = DEFAULT_LANG

        self.play_width = block_size * PLAY_AREA_COL
        self.sidebar_width = block_size * SIDEBAR_COL

        self.title_font = get_font(44, bold=True)
        self.subtitle_font = get_font(16)
        self.river_font = get_font(30, bold=True)
        self.piece_font = get_font(30, bold=True)
        self.small_piece_font = get_font(14, bold=True)
        self.tiny_piece_font = get_font(12, bold=True)
        self.notes_font = get_font(46, bold=True)
        self.subnote_font = get_font(22)
        self.text_font = get_font(22)
        self.moves_font = get_font(20)
        self.status_font = get_font(24, bold=True)
        self.bottom_font = get_font(22, bold=True)
        self.instruct_font = get_font(20)
        self.instruct_small_font = get_font(14)
        self.rules_font = get_font(14)

        # 规则说明布局：双窗口双棋盘放侧边栏双列；单棋盘放棋盘左侧（更宽裕）
        self.rules_layout = "sidebar"
        self.cell_size = CELL_SIZE
        self.board_left = BOARD_LEFT
        self.piece_radius = PIECE_RADIUS

        self.notes_pos = (self.play_width // 2, self.height // 2 - block_size * 2)
        self.header_pos = (self.play_width + block_size // 2, int(block_size * 0.8))
        self.instruct_pos = (self.play_width + block_size // 2, int(block_size * 2.1))
        # 操作说明行距收紧，面板整体上移，把空间留给棋谱
        self.instruct_row_h = 36
        self.instruct_size = (self.sidebar_width - block_size,
                              len(INSTRUCTIONS) * self.instruct_row_h)

        btn_y = self.instruct_pos[1] + self.instruct_size[1]
        self.lang_btn_rect = pygame.Rect(
            width - int(block_size * 4.5), btn_y, block_size, block_size
        )
        self.game_start_btn_rect = pygame.Rect(
            width - block_size * 3, btn_y, block_size, block_size
        )
        self.sound_btn_rect = pygame.Rect(
            width - block_size * 1.5, btn_y, block_size, block_size
        )

        self.history_area_pos = (self.play_width + block_size // 2,
                                 btn_y + block_size + 10)
        self.history_area_size = (self.sidebar_width - block_size,
                                  height - self.history_area_pos[1] - block_size // 2)

        hx, hy = self.history_area_pos
        hw, hh = self.history_area_size
        # 棋谱列表区域在每帧 draw_history_area 里按吃子实际高度动态计算
        self.moves_list_rect = pygame.Rect(hx + 2, hy + 120, hw - 4, hh - 128)
        self.line_height = self.moves_font.get_height()
        self.max_visible_rounds = max(1, self.moves_list_rect.height // self.line_height)
        self.scrollbar_width = 8
        self.move_scroll = 0
        self.scrollbar_dragging = False
        self._drag_grab_offset = 0

    def set_rules_layout(self, layout):
        """切换规则说明位置与棋盘尺寸。

        "sidebar"    单窗口双棋盘：棋盘原大居中，规则在侧边栏与按键双列
        "board_left" 其它模式（单棋盘/双窗口）：棋盘略缩小并右移，
                     左侧让出一整列放玩法说明（纵向空间更宽裕）
        """
        self.rules_layout = layout
        if layout == "board_left":
            self.cell_size = 54
            self.piece_radius = 24
            self.board_left = 156
            self.piece_font = get_font(26, bold=True)
        else:
            self.cell_size = CELL_SIZE
            self.piece_radius = PIECE_RADIUS
            self.board_left = BOARD_LEFT
            self.piece_font = get_font(30, bold=True)

    def set_perspective(self, perspective):
        self.perspective = perspective

    # ---------- 语言 ----------
    def set_lang(self, lang):
        if lang in TEXTS:
            self.lang = lang

    def toggle_lang(self):
        """中英文界面切换"""
        self.lang = "en" if self.lang == "zh" else "zh"
        return self.lang

    def tr(self, key):
        """按当前语言取文案；key 不存在时原样返回（兼容直接传入的文本）"""
        return TEXTS.get(self.lang, {}).get(key, key)

    def board_to_pixel(self, col, row):
        """格子中心像素坐标（斗兽棋在格子内行棋）"""
        if self.perspective == BLACK_SIDE:
            col = BOARD_COLS - 1 - col
            row = BOARD_ROWS - 1 - row
        return (self.board_left + col * self.cell_size + self.cell_size // 2,
                BOARD_TOP + row * self.cell_size + self.cell_size // 2)

    def pixel_to_board(self, pos):
        x, y = pos
        # 画布坐标可能是 float，先转 int 再取格子（// 对 float 返回 float）
        col = int((x - self.board_left) // self.cell_size)
        row = int((y - BOARD_TOP) // self.cell_size)
        if self.perspective == BLACK_SIDE:
            col = BOARD_COLS - 1 - col
            row = BOARD_ROWS - 1 - row
        if not (0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS):
            return None
        return (col, row)

    def draw_game_area(self, screen):
        """绘制游戏区域与斗兽棋棋盘（格子 + 小河 + 陷阱 + 兽穴）"""
        screen.fill(BACKGROUND_COLOR, rect=(0, 0, self.play_width, self.height))
        pygame.draw.rect(screen, BORDER_COLOR,
                         rect=(0, 0, self.play_width, self.height), width=1)

        title_font = self.title_font if self.lang == "zh" else self.notes_font
        title = title_font.render(self.tr("title"), True, SCORE_COLOR)
        screen.blit(title, title.get_rect(center=(self.play_width // 2, 36)))

        grid_w = BOARD_COLS * self.cell_size
        grid_h = BOARD_ROWS * self.cell_size
        frame_rect = pygame.Rect(
            self.board_left - FRAME_PADDING,
            BOARD_TOP - FRAME_PADDING,
            grid_w + FRAME_PADDING * 2,
            grid_h + FRAME_PADDING * 2,
        )
        pygame.draw.rect(screen, WOOD_FRAME, frame_rect, border_radius=6)

        inner_rect = frame_rect.inflate(-12, -12)
        pygame.draw.rect(screen, WOOD_LIGHT, inner_rect, border_radius=3)
        pygame.draw.rect(screen, WOOD_DARK, inner_rect, width=2, border_radius=3)

        self._draw_cells(screen)
        self._draw_terrains(screen)
        self._draw_grid_lines(screen)

    def _cell_screen_rect(self, col, row):
        """逻辑格子在当前视角下的屏幕矩形"""
        if self.perspective == BLACK_SIDE:
            col = BOARD_COLS - 1 - col
            row = BOARD_ROWS - 1 - row
        return pygame.Rect(self.board_left + col * self.cell_size,
                           BOARD_TOP + row * self.cell_size,
                           self.cell_size, self.cell_size)

    def _draw_cells(self, screen):
        """交替色的草地格 + 小河水面"""
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                rect = self._cell_screen_rect(col, row)
                if (col, row) in RIVER_CELLS:
                    pygame.draw.rect(screen, RIVER_COLOR, rect)
                    # 水波纹
                    aw = max(12, self.cell_size // 3)
                    for i in range(2):
                        wy = rect.top + self.cell_size // 3 + i * self.cell_size // 3
                        pygame.draw.arc(screen, RIVER_DEEP,
                                        (rect.left + 6, wy - 6, aw, 12),
                                        0, math.pi, 2)
                        pygame.draw.arc(screen, RIVER_DEEP,
                                        (rect.left + 8 + aw, wy - 6, aw, 12),
                                        0, math.pi, 2)
                else:
                    shade = WOOD_LIGHT if (col + row) % 2 == 0 else (222, 176, 112)
                    pygame.draw.rect(screen, shade, rect)

    def _draw_terrains(self, screen):
        """兽穴（红色双圈）与陷阱（交叉斜纹）"""
        for color, den in DENS.items():
            rect = self._cell_screen_rect(*den)
            cx, cy = rect.center
            pygame.draw.circle(screen, DEN_COLOR, (cx, cy), self.cell_size // 3, 3)
            pygame.draw.circle(screen, DEN_COLOR, (cx, cy), self.cell_size // 5, 2)
            label = self.small_piece_font.render("穴", True, DEN_COLOR)
            screen.blit(label, label.get_rect(center=(cx, cy)))
        for traps in TRAPS.values():
            for trap in traps:
                rect = self._cell_screen_rect(*trap)
                cx, cy = rect.center
                r = self.cell_size // 3
                pygame.draw.line(screen, TRAP_COLOR, (cx - r, cy - r), (cx + r, cy + r), 3)
                pygame.draw.line(screen, TRAP_COLOR, (cx - r, cy + r), (cx + r, cy - r), 3)
                pygame.draw.circle(screen, TRAP_COLOR, (cx, cy), r, 2)

    def _draw_grid_lines(self, screen):
        for row in range(BOARD_ROWS + 1):
            y = BOARD_TOP + row * self.cell_size
            pygame.draw.line(screen, WOOD_LINE,
                             (self.board_left, y),
                             (self.board_left + BOARD_COLS * self.cell_size, y), 2)
        for col in range(BOARD_COLS + 1):
            x = self.board_left + col * self.cell_size
            pygame.draw.line(screen, WOOD_LINE,
                             (x, BOARD_TOP),
                             (x, BOARD_TOP + BOARD_ROWS * self.cell_size), 2)

    def draw_last_move(self, screen, last_move):
        if last_move is None:
            return
        for pos in (last_move.from_pos, last_move.to_pos):
            cx, cy = self.board_to_pixel(*pos)
            r = self.piece_radius + 4
            pygame.draw.circle(screen, HIGHLIGHT_COLOR, (cx, cy), r, 2)

    def draw_legal_moves(self, screen, board, legal_moves):
        for col, row in legal_moves:
            cx, cy = self.board_to_pixel(col, row)
            if board.get_piece(col, row) is None:
                pygame.draw.circle(screen, LEGAL_DOT_COLOR, (cx, cy), 7)
                pygame.draw.circle(screen, WOOD_LINE, (cx, cy), 7, 1)
            else:
                pygame.draw.circle(screen, CAPTURE_RING_COLOR, (cx, cy), self.piece_radius + 3, 3)

    def draw_turn_indicator(self, screen, current_turn, in_check):
        board_bottom = BOARD_TOP + BOARD_ROWS * self.cell_size + FRAME_PADDING
        turn_label = self.tr("red_turn") if current_turn == RED_SIDE else self.tr("black_turn")
        turn_color = RED if current_turn == RED_SIDE else WHITE
        text = self.bottom_font.render(turn_label, True, turn_color)
        screen.blit(text, text.get_rect(center=(self.play_width // 2, board_bottom + 20)))

        if in_check:
            warn = self.bottom_font.render(self.tr("check"), True, HIGHLIGHT_COLOR)
            screen.blit(warn, warn.get_rect(center=(self.play_width // 2, board_bottom + 50)))

    def draw_sidebar(self, screen):
        """绘制侧边栏"""
        pygame.draw.rect(screen, BORDER_COLOR,
                         rect=(self.play_width + 1, 0, self.sidebar_width, self.height),
                         width=1)

        header = self.status_font.render(self.tr("panel"), True, SCORE_COLOR)
        screen.blit(header, self.header_pos)

    # 面板说明区布局：双窗口双棋盘时左列玩法规则 + 右列按键说明
    RULES_COL_W = 132   # 侧边栏规则列宽度
    BOARD_RULES_W = 122  # 棋盘左侧规则列宽度

    def draw_instructions(self, screen, color):
        """绘制操作说明；规则说明位置取决于布局：

        - sidebar 布局（单窗口双棋盘）：规则与按键在侧边栏双列并排
        - board_left 布局（单棋盘/双窗口）：侧边栏恢复按键单列，
          玩法规则由 draw_board_rules 画到棋盘左侧空列
        """
        if self.rules_layout == "board_left":
            self._draw_keys_column(screen, color, self.instruct_pos[0],
                                   self.play_width + self.sidebar_width - self.block_size // 2,
                                   full_font=True)
            return

        x, y = self.instruct_pos
        keys_x = x + self.RULES_COL_W + 8
        keys_right = self.play_width + self.sidebar_width - self.block_size // 2

        # 列标题
        rules_head = self.subtitle_font.render(self.tr("col_rules"), True, HIGHLIGHT_COLOR)
        keys_head = self.subtitle_font.render(self.tr("col_keys"), True, HIGHLIGHT_COLOR)
        screen.blit(rules_head, (x, y - 22))
        screen.blit(keys_head, (keys_x, y - 22))

        # 左列：玩法规则（小字体按宽度换行，裁剪到按钮行上方）
        clip = pygame.Rect(self.play_width + 2, y - 24,
                           self.RULES_COL_W + 18,
                           self.lang_btn_rect.y - y + 18)
        prev_clip = screen.get_clip()
        screen.set_clip(clip)
        row_h = self.rules_font.get_height() + 1
        cy = y
        for line in RULES_LINES[self.lang]:
            for seg in self._wrap_text(line, self.RULES_COL_W):
                img = self.rules_font.render(seg, True, color)
                screen.blit(img, (x, cy))
                cy += row_h
            cy += 1  # 条目间距
        screen.set_clip(prev_clip)

        # 右列：按键说明（窄列小字体）
        self._draw_keys_column(screen, color, keys_x, keys_right, full_font=False)

    def _draw_keys_column(self, screen, color, x, right, full_font):
        """按键说明列：desc 左对齐、按键右对齐"""
        y = self.instruct_pos[1]
        text_idx = 1 if self.lang == "zh" else 2
        key_idx = 0 if self.lang == "zh" else 1
        font = self.instruct_font if full_font else self.instruct_small_font
        row_step = self.instruct_row_h if full_font else 34
        key_col_x = x + 220 if full_font else None
        for i, entry in enumerate(INSTRUCTIONS):
            key = entry[0]
            if isinstance(key, (tuple, list)):  # 鼠标动作的"按键"也是双语的
                key = key[key_idx]
            desc = entry[text_idx]
            row_y = y + i * row_step
            desc_img = font.render(desc, True, color)
            key_img = font.render(key, True, color)
            screen.blit(desc_img, (x, row_y))
            if full_font:
                screen.blit(key_img, (key_col_x, row_y))
            else:
                screen.blit(key_img, (right - key_img.get_width(), row_y))

    def draw_board_rules(self, screen, color):
        """board_left 布局：在棋盘左侧空列绘制玩法/获胜规则"""
        x = 8
        top = BOARD_TOP - 20
        bottom = BOARD_TOP + BOARD_ROWS * self.cell_size
        head = self.subtitle_font.render(self.tr("col_rules"), True, HIGHLIGHT_COLOR)
        screen.blit(head, (x, top))
        clip = pygame.Rect(2, top + 22, self.board_left - 24, bottom - top - 22)
        prev_clip = screen.get_clip()
        screen.set_clip(clip)
        row_h = self.rules_font.get_height() + 2
        cy = top + 26
        for line in RULES_LINES[self.lang]:
            for seg in self._wrap_text(line, self.BOARD_RULES_W):
                img = self.rules_font.render(seg, True, color)
                screen.blit(img, (x, cy))
                cy += row_h
            cy += 5  # 条目间距（左侧空间宽裕，放松行距）
        screen.set_clip(prev_clip)

    def _wrap_text(self, text, max_w):
        """按渲染宽度折行；中文按字符切，英文按单词切，超长词按字符拆"""
        font = self.rules_font
        if font.size(text)[0] <= max_w:
            return [text]
        lines, cur = [], ""
        if self.lang == "zh":
            for ch in text:
                if font.size(cur + ch)[0] > max_w:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
        else:
            words = []
            for word in text.split(" "):
                while font.size(word)[0] > max_w:
                    cut = len(word)
                    while cut > 1 and font.size(word[:cut])[0] > max_w:
                        cut -= 1
                    words.append(word[:cut])
                    word = word[cut:]
                words.append(word)
            for word in words:
                trial = (cur + " " + word).strip()
                if font.size(trial)[0] > max_w:
                    if cur:
                        lines.append(cur)
                    cur = word
                else:
                    cur = trial
        if cur:
            lines.append(cur)
        return lines

    def draw_score(self, screen, red_score, black_score):
        """在棋盘下方绘制双方吃子得分"""
        text = self.bottom_font.render(
            f'{self.tr("score")}: {red_score} : {black_score}', True, SCORE_COLOR)
        board_bottom = BOARD_TOP + BOARD_ROWS * self.cell_size + FRAME_PADDING
        screen.blit(text, text.get_rect(center=(self.play_width // 2, board_bottom + 84)))

    def draw_text(self, screen, text, subtext=None):
        """绘制游戏状态文本；text 是状态键（如 'GAME BEGIN'），subtext 是文案 key"""
        if text == 'GAME IS RUNNING':
            return

        state_keys = {
            'GAME BEGIN': 'begin',
            'GAME PAUSE': 'pause',
            'RED WINS': 'red_wins',
            'BLACK WINS': 'black_wins',
        }
        main_text = self.tr(state_keys.get(text, text))

        if subtext == "press_enter":
            sub_line = self.tr("press_enter")
        elif subtext:
            sub_line = f"{self.tr(subtext)} | {self.tr('restart_hint')}"
        else:
            sub_line = None

        box_h = 160 if sub_line else 124
        box_rect = pygame.Rect(0, 0, self.play_width - 60, box_h)
        box_rect.center = (self.notes_pos[0], self.notes_pos[1] + 26)

        backdrop = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
        backdrop.fill((20, 20, 20, 225))
        screen.blit(backdrop, box_rect.topleft)
        pygame.draw.rect(screen, SCORE_COLOR, box_rect, width=1, border_radius=4)

        rendered = self.notes_font.render(main_text, True, NOTES_COLOR)
        top_y = box_rect.top + 14
        if sub_line:
            screen.blit(rendered, rendered.get_rect(midtop=(box_rect.centerx, top_y + 10)))
        else:
            screen.blit(rendered, rendered.get_rect(midtop=(box_rect.centerx, top_y + 24)))

        if sub_line:
            sub = self.text_font.render(sub_line, True, WHITE)
            screen.blit(sub, sub.get_rect(midtop=(box_rect.centerx, top_y + 94)))

    def _captured_group_height(self, pieces, max_width):
        """吃子组实际占用的高度（0~2 行），与 _draw_captured_group 的布局一致"""
        count = len(pieces)
        if count == 0:
            return 0
        radius, step, row_step = 13, 30, 28
        per_row = max(1, (max_width - radius * 2) // step + 1)
        if count > per_row * 2:
            radius, row_step = 10, 24
            per_row = max(1, (max_width - radius * 2) // (radius * 2 + 4) + 1)
        rows = min(2, (count + per_row - 1) // per_row)
        return rows * row_step

    def draw_history_area(self, screen, history, captured_by_red, captured_by_black,
                          status_line=None):
        """绘制吃子与棋谱记录区域；吃子区按实际占用压缩，空间留给棋谱。

        status_line：棋谱区顶部常驻的对弈模式/机器人等级提示（亮金色）
        """
        x, y = self.history_area_pos
        w, h = self.history_area_size
        pygame.draw.rect(screen, SCORE_COLOR, (x, y, w, h), width=1)

        pad = 10
        label = self.text_font.render(self.tr("captured"), True, SCORE_COLOR)
        screen.blit(label, (x + pad, y + 6))

        # 两组吃子紧凑排布：没吃子不占高度
        gy = y + 34
        red_h = self._captured_group_height(captured_by_red, w - 2 * pad)
        black_h = self._captured_group_height(captured_by_black, w - 2 * pad)
        if red_h:
            self._draw_captured_group(screen, captured_by_red, x + pad, gy, w - 2 * pad)
            gy += red_h + 4
        if black_h:
            self._draw_captured_group(screen, captured_by_black, x + pad, gy, w - 2 * pad)
            gy += black_h + 4

        divider_y = max(gy + 2, y + 38)
        pygame.draw.line(screen, SCORE_COLOR, (x + 1, divider_y), (x + w - 1, divider_y), 1)

        moves_label = self.text_font.render(self.tr("moves"), True, SCORE_COLOR)
        screen.blit(moves_label, (x + pad, divider_y + 4))

        # 对弈模式/机器人等级提示放在「棋谱」标签右侧同一行，
        # 不独占一行，棋谱区能多显示最近几条记录
        if status_line:
            status_img = self.subtitle_font.render(status_line, True, HIGHLIGHT_COLOR)
            sx = x + pad + moves_label.get_width() + 12
            if sx + status_img.get_width() <= x + w - pad:
                screen.blit(status_img, (sx, divider_y + 8))
            else:  # 空间不够才换行
                screen.blit(status_img, (x + pad, divider_y + 28))

        # 棋谱列表区域：从标题下方一直到面板底部，每帧按实际高度更新
        list_top = divider_y + 32
        self.moves_list_rect = pygame.Rect(
            x + 2, list_top, w - 4, max(0, y + h - list_top - 8))
        self.max_visible_rounds = max(1, self.moves_list_rect.height // self.line_height)

        max_scroll = self.max_move_scroll(len(history))
        self.move_scroll = max(0, min(self.move_scroll, max_scroll))

        rounds = []
        for i in range(0, len(history), 2):
            red_record = history[i]
            black_record = history[i + 1] if i + 1 < len(history) else None
            rounds.append((i // 2 + 1, red_record, black_record))

        end_idx = len(rounds) - self.move_scroll
        start_idx = max(0, end_idx - self.max_visible_rounds)
        visible_rounds = rounds[start_idx:end_idx]

        list_rect = self.moves_list_rect
        num_w = self.moves_font.size("000. ")[0]
        col_w = self.moves_font.size("炮二平五")[0] + 16

        screen.set_clip(list_rect)
        for row_offset, (move_no, red_record, black_record) in enumerate(visible_rounds):
            cy = list_rect.y + row_offset * self.line_height
            num_img = self.moves_font.render(f"{move_no}.", True, SCORE_COLOR)
            screen.blit(num_img, (x + pad, cy))
            red_text = ("◆" if red_record.by_robot else "") + red_record.notation
            red_img = self.moves_font.render(red_text, True, RED)
            screen.blit(red_img, (x + pad + num_w, cy))
            if black_record is not None:
                black_text = ("◆" if black_record.by_robot else "") + black_record.notation
                black_img = self.moves_font.render(black_text, True, WHITE)
                screen.blit(black_img, (x + pad + num_w + col_w, cy))
        screen.set_clip(None)

        thumb = self.scrollbar_thumb_rect(len(history))
        if thumb is not None:
            track = self.scrollbar_track_rect()
            pygame.draw.rect(screen, (68, 68, 68), track, border_radius=4)
            thumb_color = HIGHLIGHT_COLOR if self.scrollbar_dragging else (196, 168, 62)
            pygame.draw.rect(screen, thumb_color, thumb, border_radius=4)

    def reset_move_scroll(self):
        self.move_scroll = 0
        self.scrollbar_dragging = False

    def max_move_scroll(self, history_len):
        total_rounds = (history_len + 1) // 2
        return max(0, total_rounds - self.max_visible_rounds)

    def scrollbar_track_rect(self):
        r = self.moves_list_rect
        return pygame.Rect(r.right - self.scrollbar_width - 2, r.top,
                           self.scrollbar_width, r.height)

    def scrollbar_thumb_rect(self, history_len):
        max_scroll = self.max_move_scroll(history_len)
        if max_scroll <= 0:
            return None
        track = self.scrollbar_track_rect()
        total_rounds = (history_len + 1) // 2
        thumb_h = max(24, int(track.height * self.max_visible_rounds / total_rounds))
        travel = track.height - thumb_h
        offset = round(travel * (max_scroll - self.move_scroll) / max_scroll)
        return pygame.Rect(track.x, track.y + offset, track.width, thumb_h)

    def is_over_moves(self, pos):
        return self.moves_list_rect.collidepoint(pos)

    def scroll_moves(self, steps, history_len):
        max_scroll = self.max_move_scroll(history_len)
        self.move_scroll = max(0, min(max_scroll, self.move_scroll + steps))

    def handle_scrollbar_press(self, pos, history_len):
        thumb = self.scrollbar_thumb_rect(history_len)
        if thumb is None:
            return False
        if thumb.inflate(8, 4).collidepoint(pos):
            self.scrollbar_dragging = True
            if thumb.collidepoint(pos):
                self._drag_grab_offset = pos[1] - thumb.y
            else:
                self._drag_grab_offset = thumb.height // 2
                self.drag_scrollbar_to(pos[1], history_len)
            return True
        return False

    def drag_scrollbar_to(self, mouse_y, history_len):
        if not self.scrollbar_dragging:
            return
        max_scroll = self.max_move_scroll(history_len)
        if max_scroll <= 0:
            return
        track = self.scrollbar_track_rect()
        thumb = self.scrollbar_thumb_rect(history_len)
        travel = track.height - thumb.height
        if travel <= 0:
            return
        top = max(track.y, min(track.bottom - thumb.height, mouse_y - self._drag_grab_offset))
        ratio = (top - track.y) / travel
        self.move_scroll = max(0, min(max_scroll, round(max_scroll * (1.0 - ratio))))

    def stop_scrollbar_drag(self):
        self.scrollbar_dragging = False

    def _draw_captured_group(self, screen, pieces, x, y, max_width):
        count = len(pieces)
        if count == 0:
            return

        radius = 13
        step = radius * 2 + 4
        row_step = radius * 2 + 2
        font = self.small_piece_font
        per_row = max(1, (max_width - radius * 2) // step + 1)

        if count > per_row * 2:
            radius = 10
            font = self.tiny_piece_font
            row_step = radius * 2 + 4
            per_row = max(1, (max_width - radius * 2) // (radius * 2 + 4) + 1)
            step = min(radius * 2 + 4, (max_width - radius * 2) / max(1, per_row - 1))

        for i, piece in enumerate(pieces):
            row, col = divmod(i, per_row)
            if row >= 2:
                break
            cx = round(x + radius + col * step)
            cy = y + row * row_step + radius
            pygame.draw.circle(screen, PIECE_EDGE, (cx, cy), radius)
            pygame.draw.circle(screen, PIECE_FACE, (cx, cy), radius - 2)
            glyph = font.render(piece.label, True, piece.ui_color)
            screen.blit(glyph, glyph.get_rect(center=(cx, cy - 1)))

    def draw_buttons(self, screen, is_muted, is_paused,
                     sound_on_img, sound_off_img,
                     game_start_img, game_pause_img):
        """绘制控制按钮"""
        sound_img = sound_off_img if is_muted else sound_on_img
        screen.blit(sound_img, self.sound_btn_rect)

        game_img = game_start_img if is_paused else game_pause_img
        screen.blit(game_img, self.game_start_btn_rect)

    def draw_lang_button(self, screen):
        """绘制中/英文切换按钮：做成一枚象棋棋子，显示当前语言，点击切换"""
        rect = self.lang_btn_rect
        cx, cy = rect.center
        radius = rect.width // 2 - 2

        # 棋子风格：阴影 + 木边 + 木面，与棋盘上的棋子一致
        pygame.draw.circle(screen, PIECE_SHADOW, (cx + 1, cy + 2), radius)
        pygame.draw.circle(screen, PIECE_EDGE, (cx, cy), radius)
        pygame.draw.circle(screen, PIECE_FACE, (cx, cy), radius - 2)
        pygame.draw.circle(screen, PIECE_EDGE, (cx, cy), radius - 5, 1)

        if self.lang == "zh":
            glyph = "中"
            font = get_font(24, bold=True)
        else:
            glyph = "EN"
            font = get_font(15, bold=True)
        text = font.render(glyph, True, DARK_RED)
        screen.blit(text, text.get_rect(center=(cx, cy - 1)))
