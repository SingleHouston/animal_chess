"""斗兽棋 AI：迭代加深 Alpha-Beta + 静止期搜索 + 三档难度

- easy   初级：只看 1 层（眼前得失），带随机性，适合新手
- medium 中级：最多 3 层 + 静止期搜索（吃子算到底，基本不送子）
- hard   高级：最多 6 层迭代加深 + 静止期搜索 + 地形/进攻评估

评估要点（斗兽棋特有）：
- 兽穴是胜负点：离对方兽穴越近奖励越高，逼近兽穴有压制奖励
- 陷阱很危险：己方兽走进对方陷阱会大扣分（可被任何兽吃）
- 鼠象关系：大象怕老鼠，老鼠活着时大象上前线要扣分
"""
import random
import time

from settings import *

MATE_SCORE = 100000
INF = MATE_SCORE * 10

LEVELS = {
    "easy":   {"depth": 1, "time": 0.4, "jitter": 60, "rich_eval": False},
    "medium": {"depth": 3, "time": 1.2, "jitter": 0,  "rich_eval": False},
    "hard":   {"depth": 6, "time": 2.0, "jitter": 0,  "rich_eval": True},
}


def _den_distance(col, row, color):
    """到对方兽穴的曼哈顿距离"""
    dc, dr = DENS[Board_opponent(color)]
    return abs(col - dc) + abs(row - dr)


def Board_opponent(color):
    return BLACK_SIDE if color == RED_SIDE else RED_SIDE


class _SearchTimeout(Exception):
    """搜索超时：立即中断整棵搜索树，外层用上一完整深度的结果"""


class ChessAI:
    def __init__(self, level="medium"):
        self.nodes = 0
        self._deadline = 0.0
        self._rng = random.Random()
        self.set_level(level)

    def set_level(self, level):
        cfg = LEVELS.get(level, LEVELS["medium"])
        self.level = level if level in LEVELS else "medium"
        self.max_depth = cfg["depth"]
        self.time_limit = cfg["time"]
        self.jitter = cfg["jitter"]
        self.rich_eval = cfg["rich_eval"]

    # ---------- 对外接口 ----------
    def choose_move(self, board, color):
        """返回 (from_pos, to_pos)；无棋可走返回 None

        迭代加深：1 -> max_depth 逐层搜索，每层完整搜完才更新最佳；
        超时中断当前层，返回上一完整深度的结果。
        """
        moves = self._ordered_moves(board, color)
        if not moves:
            return None
        self._deadline = time.monotonic() + self.time_limit
        self.nodes = 0
        best = None       # (from, to)
        best_score = -INF
        for depth in range(1, self.max_depth + 1):
            try:
                score, move, ordered = self._search_root(board, color, depth, moves)
            except _SearchTimeout:
                break
            if move is not None:
                best, best_score = move, score
                moves = ordered  # PV 排序：最佳走法排最前，加速下一层剪枝
            if best_score >= MATE_SCORE - 100:
                break  # 已找到必杀，不用继续加深
        if best is None:
            # 极端兜底：任何合法走法都比不走强
            best = (moves[0][0].pos, moves[0][1])
        return best

    def _search_root(self, board, color, depth, moves):
        """按指定深度完整搜索全部根走法；返回 (best_score, best_move, 排序后的走法)"""
        alpha = -INF
        best = None
        best_score = -INF
        scored = []
        for piece, to in moves:
            frm = piece.pos
            state = self._fast_make(board, piece, to)
            try:
                score = -self._search(board, depth - 1, -INF, -alpha,
                                      board.opponent(color), 1)
            finally:
                self._fast_undo(board, state)
            scored.append((score, (piece, to)))
            # 用 None 兜底，分数恰好 -INF（唯一活棋必败）也必须能选中
            if best is None or score > best_score:
                best_score, best = score, (frm, to)
            alpha = max(alpha, best_score)
        scored.sort(key=lambda s: s[0], reverse=True)
        ordered = [(p, t) for _, (p, t) in scored]
        return best_score, best, ordered

    # ---------- 快速走子/撤销（不生成记谱、不进历史，大幅提速）----------
    @staticmethod
    def _fast_make(board, piece, to):
        state = (piece, piece.pos, board.grid[to[1]][to[0]])
        board.grid[piece.row][piece.col] = None
        board.grid[to[1]][to[0]] = piece
        piece.col, piece.row = to
        return state

    @staticmethod
    def _fast_undo(board, state):
        piece, frm, captured = state
        board.grid[piece.row][piece.col] = captured
        piece.col, piece.row = frm
        board.grid[frm[1]][frm[0]] = piece

    # ---------- 搜索 ----------
    def _timed_out(self):
        return time.monotonic() > self._deadline

    def _search(self, board, depth, alpha, beta, color, ply):
        self.nodes += 1
        if self.nodes % 128 == 0 and self._timed_out():
            raise _SearchTimeout()
        if board.find_king(color) is None:
            return -MATE_SCORE + ply
        # 走进对方兽穴立即获胜（make 后由对方的 find_king 检测）
        if depth == 0:
            return self._quiesce(board, alpha, beta, color, ply)

        moves = self._ordered_moves(board, color)
        if not moves:
            return -MATE_SCORE + ply  # 无棋可走判负，ply 小者优先

        enemy = board.opponent(color)
        best = -INF
        for piece, to in moves:
            state = self._fast_make(board, piece, to)
            try:
                score = -self._search(board, depth - 1, -beta, -alpha, enemy, ply + 1)
            finally:
                self._fast_undo(board, state)
            if score > best:
                best = score
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        return best

    def _quiesce(self, board, alpha, beta, color, ply):
        """静止期搜索：叶子节点把连续吃子算到底，防止'送子看不见'"""
        self.nodes += 1
        if self.nodes % 128 == 0 and self._timed_out():
            raise _SearchTimeout()
        if board.find_king(color) is None:
            return -MATE_SCORE + ply

        stand_pat = self._evaluate(board, color)
        if stand_pat >= beta:
            return beta
        if stand_pat > alpha:
            alpha = stand_pat

        enemy = board.opponent(color)
        # 只展开吃子走法（吃大优先），带 delta 剪枝
        captures = []
        for piece in board.all_pieces(color):
            for to in board.get_pseudo_legal_moves(piece):
                target = board.grid[to[1]][to[0]]
                if target is not None:
                    captures.append((target.value, piece, to))
        captures.sort(key=lambda c: c[0], reverse=True)

        for victim_value, piece, to in captures:
            # delta 剪枝：吃了也追不回分差就不用算了
            if stand_pat + victim_value + 60 < alpha:
                continue
            state = self._fast_make(board, piece, to)
            try:
                score = -self._quiesce(board, -beta, -alpha, enemy, ply + 1)
            finally:
                self._fast_undo(board, state)
            if score >= beta:
                return beta
            if score > alpha:
                alpha = score
        return alpha

    # ---------- 走法生成与排序 ----------
    def _ordered_moves(self, board, color):
        """生成某方全部走法，吃子 MVV-LVA 优先，进穴绝杀排最前"""
        enemy_den = DENS[Board_opponent(color)]
        moves = []
        for piece in board.all_pieces(color):
            # get_legal_moves 含反复棋禁令过滤（搜索深层不追踪历史，按根节点处理）
            for to in board.get_legal_moves(piece):
                moves.append((piece, to))
        moves.sort(key=lambda m: self._move_order_score(board, m, enemy_den),
                   reverse=True)
        return moves

    @staticmethod
    def _move_order_score(board, move, enemy_den):
        piece, (col, row) = move
        if (col, row) == enemy_den:
            return 10 ** 7  # 进穴直接赢
        target = board.grid[row][col]
        if target is not None:
            return target.value * 10 - piece.value
        return 0

    # ---------- 评估 ----------
    def _evaluate(self, board, color):
        score = 0
        for piece in board.all_pieces():
            value = piece.value + self._positional(piece)
            if piece.color == color:
                score += value
            else:
                score -= value
        if self.rich_eval:
            score += self._rich_eval(board, color)
        return score

    @staticmethod
    def _positional(piece):
        """位置分：逼近对方兽穴有奖励，走进对方陷阱大扣分"""
        score = 0
        # 前进奖励：离对方兽穴越近越好（最大 12 格距离）
        dist = _den_distance(piece.col, piece.row, piece.color)
        score += (12 - dist) * 6
        # 陷阱：己方兽在对方陷阱里随时会被白吃，扣重分
        if (piece.col, piece.row) in TRAPS[Board_opponent(piece.color)]:
            score -= piece.value // 2
        return score

    def _rich_eval(self, board, color):
        """高级评估：机动性 + 威胁值 + 压制兽穴 + 鼠象牵制"""
        enemy = board.opponent(color)
        score = 0

        my_moves = enemy_moves = 0
        my_threat = enemy_threat = 0
        enemy_den = DENS[enemy]
        enemy_den_zone = set()
        dc0, dr0 = enemy_den
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                enemy_den_zone.add((dc0 + dc, dr0 + dr))

        for piece in board.all_pieces():
            pseudo = board.get_pseudo_legal_moves(piece)
            mine = piece.color == color
            if mine:
                my_moves += len(pseudo)
            else:
                enemy_moves += len(pseudo)

            for (tc, tr) in pseudo:
                target = board.grid[tr][tc]
                if target is not None and target.color != piece.color:
                    if mine:
                        my_threat += target.value // 12
                    else:
                        enemy_threat += target.value // 12
                if mine and (tc, tr) in enemy_den_zone:
                    score += 8  # 压制对方兽穴周围

        score += (my_threat - enemy_threat)
        score += (my_moves - enemy_moves)

        # 鼠象牵制：对方有鼠时，我的大象离对方鼠越远越安全
        my_elephants = [p for p in board.all_pieces(color) if p.piece_type == ELEPHANT]
        enemy_rats = [p for p in board.all_pieces(enemy) if p.piece_type == RAT]
        for e in my_elephants:
            for r in enemy_rats:
                d = abs(e.col - r.col) + abs(e.row - r.row)
                score += min(d, 6) * 3  # 距离越远越好（上限 18）

        # 己方兽穴受到直接攻击时警报扣分
        my_den = DENS[color]
        if board.is_square_attacked(my_den[0], my_den[1], enemy):
            score -= 120
        return score
