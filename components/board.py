"""斗兽棋棋盘与规则

规则要点：
- 7 列 x 9 行，格子内行棋；每方 8 只兽：鼠猫狗狼豹虎狮象（战斗力 1~8）
- 普通走法：上下左右一格；大兽吃小兽（同级可吃）
- 鼠吃象（但水中的鼠不能吃岸上的象）；象不能吃鼠
- 只有鼠能下水；水中的鼠只能吃水中的鼠
- 狮/虎可以纵向或横向跳过小河，但河中有鼠（无论敌我）时不能跳
- 走进对方陷阱的兽失去战斗力，可被对方任何兽吃
- 自己的兽不能进自己的兽穴；走进对方兽穴即获胜；吃光对方所有兽也获胜
- 为兼容搜索引擎接口：find_king 返回"存活标记"（输掉时返回 None），
  is_in_check 恒为 False（斗兽棋没有将军概念，伪合法走法即合法走法）
"""
from dataclasses import dataclass
from typing import List, Optional, Tuple

from settings import *
from components.piece import Piece

Pos = Tuple[int, int]

_FILES = "abcdefg"


@dataclass
class MoveRecord:
    piece: Piece
    from_pos: Pos
    to_pos: Pos
    captured: Optional[Piece]
    notation: str
    by_robot: bool = False  # 是否机器人走的（棋谱里加标记）


class Board:
    def __init__(self):
        self.grid: List[List[Optional[Piece]]] = []
        self.history: List[MoveRecord] = []
        self.reset()

    def reset(self):
        self.grid = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
        self.history = []

        # 标准开局（双方 180° 旋转对称）
        layout = [
            # (piece_type, col, row)
            (LION, 0, 0), (TIGER, 6, 0),
            (DOG, 1, 1), (CAT, 5, 1),
            (RAT, 0, 2), (LEOPARD, 2, 2), (WOLF, 4, 2), (ELEPHANT, 6, 2),
            (TIGER, 0, 8), (LION, 6, 8),
            (CAT, 1, 7), (DOG, 5, 7),
            (ELEPHANT, 0, 6), (WOLF, 2, 6), (LEOPARD, 4, 6), (RAT, 6, 6),
        ]
        for piece_type, col, row in layout:
            color = BLACK_SIDE if row <= 2 else RED_SIDE
            self.grid[row][col] = Piece(piece_type, color, col, row)

    # ---------- 基础 ----------
    @staticmethod
    def opponent(color):
        return BLACK_SIDE if color == RED_SIDE else RED_SIDE

    @staticmethod
    def in_bounds(col, row):
        return 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS

    @staticmethod
    def is_water(col, row):
        return (col, row) in RIVER_CELLS

    @staticmethod
    def is_den(col, row):
        return (col, row) in DENS.values()

    def get_piece(self, col, row):
        if not self.in_bounds(col, row):
            return None
        return self.grid[row][col]

    def all_pieces(self, color=None):
        pieces = []
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                piece = self.grid[row][col]
                if piece is not None and (color is None or piece.color == color):
                    pieces.append(piece)
        return pieces

    # ---------- 搜索引擎兼容接口 ----------
    def find_king(self, color):
        """斗兽棋没有"王"：返回存活标记。

        己方兽穴被敌人占领或己方无子 => 已输，返回 None；
        否则返回 True（AI 只判断是否为 None）。
        """
        den_col, den_row = DENS[color]
        occupant = self.grid[den_row][den_col]
        if occupant is not None and occupant.color != color:
            return None
        if not self.all_pieces(color):
            return None
        return True

    @staticmethod
    def is_in_check(color):
        """斗兽棋没有将军概念"""
        return False

    def is_square_attacked(self, col, row, by_color):
        for piece in self.all_pieces(by_color):
            if (col, row) in self.get_pseudo_legal_moves(piece):
                return True
        return False

    def is_den_threatened(self, color):
        """己方兽穴下一手可能被进占（用于界面警示）"""
        den_col, den_row = DENS[color]
        return self.is_square_attacked(den_col, den_row, self.opponent(color))

    def den_winner(self):
        """有兽走进对方兽穴时返回胜方，否则 None"""
        for color, (col, row) in DENS.items():
            occupant = self.grid[row][col]
            if occupant is not None and occupant.color != color:
                return occupant.color
        return None

    # ---------- 吃子规则 ----------
    def can_capture(self, attacker, target):
        """attacker 能否吃 target（不含同色/空格判断）"""
        if target is None:
            return True
        if target.color == attacker.color:
            return False
        # 对方落入我方陷阱：任何兽都可吃
        if (target.col, target.row) in TRAPS[attacker.color]:
            return True
        # 鼠象相克：鼠可吃象（水中的鼠不能吃岸上的象），象不能吃鼠
        attacker_wet = self.is_water(attacker.col, attacker.row)
        target_wet = self.is_water(target.col, target.row)
        if attacker.piece_type == RAT and target.piece_type == ELEPHANT:
            return not attacker_wet
        if attacker.piece_type == ELEPHANT and target.piece_type == RAT:
            return False
        return attacker.rank >= target.rank

    # ---------- 走法生成 ----------
    def get_pseudo_legal_moves(self, piece):
        moves = []
        col, row = piece.col, piece.row
        color = piece.color
        ptype = piece.piece_type
        own_den = DENS[color]

        for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nc, nr = col + dc, row + dr
            if not self.in_bounds(nc, nr):
                continue
            if (nc, nr) == own_den:
                continue  # 自己的兽不能进自己的兽穴

            if self.is_water(nc, nr):
                if ptype == RAT:
                    target = self.grid[nr][nc]
                    if target is None or self.can_capture(piece, target):
                        moves.append((nc, nr))
                elif ptype in (LION, TIGER):
                    # 狮虎跳河：沿直线跳过连续水域，河中有鼠（敌我）则不能跳
                    jump_c, jump_r = nc, nr
                    blocked = False
                    while self.in_bounds(jump_c, jump_r) and self.is_water(jump_c, jump_r):
                        swimmer = self.grid[jump_r][jump_c]
                        if swimmer is not None:
                            blocked = True  # 河里只可能有鼠
                            break
                        jump_c += dc
                        jump_r += dr
                    if blocked or not self.in_bounds(jump_c, jump_r):
                        continue
                    if (jump_c, jump_r) == own_den:
                        continue
                    target = self.grid[jump_r][jump_c]
                    if target is None or self.can_capture(piece, target):
                        moves.append((jump_c, jump_r))
                # 其它兽不能下水
                continue

            target = self.grid[nr][nc]
            if target is None or self.can_capture(piece, target):
                moves.append((nc, nr))
        return moves

    def _shuttle_forbidden(self, color):
        """反复棋禁令：某方最近三步形成 A->B->A->B 往返时，下一步禁止再走 B->A。

        两条豁免：
        - 仅约束主动方：位于 B 的棋子正被对方攻击（被追击逃窜）时不适用
        - 死局豁免：禁掉后没有任何其它合法走法时不适用，避免卡死

        返回被禁止的 (from_pos, to_pos) 走法集合。
        """
        own = [r for r in self.history if r.piece.color == color]
        if len(own) < 3:
            return set()
        m1, m2, m3 = own[-3], own[-2], own[-1]
        # m1: A->B，m2: B->A，m3: A->B（第三步行成完整反复）
        if not (m2.from_pos == m1.to_pos and m2.to_pos == m1.from_pos
                and m3.from_pos == m2.to_pos and m3.to_pos == m2.from_pos):
            return set()
        # 被动方豁免：棋子正被追击，只是逃命
        if self.is_square_attacked(m3.to_pos[0], m3.to_pos[1],
                                   self.opponent(color)):
            return set()
        forbidden = {(m3.to_pos, m3.from_pos)}  # 禁止下一步 B->A
        # 死局豁免：该棋子被形势所逼无其它走法时，不冻结它
        piece = self.grid[m3.to_pos[1]][m3.to_pos[0]]
        if piece is not None and not self._piece_has_alternative(piece, forbidden):
            return set()
        return forbidden

    def _piece_has_alternative(self, piece, forbidden):
        """该棋子除被禁走法外是否还有其它走法（不含反复棋过滤，避免递归）"""
        for to in self.get_pseudo_legal_moves(piece):
            if (piece.pos, to) not in forbidden:
                return True
        return False

    def is_legal_move(self, piece, to_col, to_row):
        if self.get_piece(piece.col, piece.row) is not piece:
            return False
        if (to_col, to_row) not in self.get_pseudo_legal_moves(piece):
            return False
        # 反复棋禁令
        if (piece.pos, (to_col, to_row)) in self._shuttle_forbidden(piece.color):
            return False
        return True

    def get_legal_moves(self, piece):
        moves = self.get_pseudo_legal_moves(piece)
        forbidden = self._shuttle_forbidden(piece.color)
        if forbidden:
            moves = [m for m in moves if (piece.pos, m) not in forbidden]
        return moves

    def has_legal_moves(self, color):
        for piece in self.all_pieces(color):
            if self.get_pseudo_legal_moves(piece):
                return True
        return False

    # ---------- 记谱 ----------
    @staticmethod
    def _cell_str(col, row):
        return f"{_FILES[col]}{row + 1}"

    def format_notation(self, piece, to_col, to_row):
        return (f"{piece.label}{self._cell_str(piece.col, piece.row)}"
                f"-{self._cell_str(to_col, to_row)}")

    # ---------- 走子 / 撤销 ----------
    def make_move(self, piece, to_col, to_row):
        if not self.is_legal_move(piece, to_col, to_row):
            return None

        notation = self.format_notation(piece, to_col, to_row)
        from_pos = (piece.col, piece.row)
        captured = self.grid[to_row][to_col]

        self.grid[from_pos[1]][from_pos[0]] = None
        self.grid[to_row][to_col] = piece
        piece.col, piece.row = to_col, to_row

        record = MoveRecord(piece, from_pos, (to_col, to_row), captured, notation)
        self.history.append(record)
        return record

    def undo(self):
        if not self.history:
            return None

        record = self.history.pop()
        from_col, from_row = record.from_pos
        to_col, to_row = record.to_pos

        record.piece.pos = record.from_pos
        self.grid[from_row][from_col] = record.piece
        self.grid[to_row][to_col] = record.captured
        return record

    def captured_by(self, color):
        return [r.captured for r in self.history if r.captured is not None and r.piece.color == color]

    def material_score(self, color):
        return sum(p.value for p in self.captured_by(color))
