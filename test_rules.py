# 斗兽棋规则单元测试（开发自测用，非游戏文件）
import pygame
pygame.init()
from components.board import Board
from components.piece import Piece
from settings import *


def empty_board():
    b = Board()
    b.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
    b.history = []
    return b


b = Board()
assert len(b.all_pieces()) == 16, "开局应为 16 只兽"
print("setup OK")

# 普通走法
dog = b.get_piece(1, 1)
print("dog moves:", sorted(b.get_legal_moves(dog)))

# 鼠下水
b2 = empty_board()
rat = Piece(RAT, RED_SIDE, 1, 2)
b2.grid[2][1] = rat
assert (1, 3) in b2.get_legal_moves(rat), "鼠应能下水"
print("rat swim OK")

# 狮纵跳过河
lion = Piece(LION, RED_SIDE, 1, 2)
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[2][1] = lion
assert (1, 6) in b2.get_legal_moves(lion), "狮应能纵跳过河"
print("lion jump OK")

# 河里有鼠挡路不能跳
b2.grid[4][1] = Piece(RAT, BLACK_SIDE, 1, 4)
assert (1, 6) not in b2.get_legal_moves(lion), "河中有鼠应不能跳"
b2.grid[4][1] = None
print("jump blocked by rat OK")

# 虎横跳过河
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[3][0] = Piece(TIGER, RED_SIDE, 0, 3)
assert (3, 3) in b2.get_legal_moves(b2.grid[3][0]), "虎应能横跳过河"
print("tiger side jump OK")

# 吃子等级
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[3][3] = Piece(WOLF, RED_SIDE, 3, 3)
b2.grid[3][4] = Piece(LEOPARD, BLACK_SIDE, 4, 3)
b2.grid[2][3] = Piece(DOG, BLACK_SIDE, 3, 2)
moves = b2.get_legal_moves(b2.grid[3][3])
assert (4, 3) not in moves and (3, 2) in moves
print("rank capture OK")

# 鼠吃象 / 象不能吃鼠
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[3][3] = Piece(RAT, RED_SIDE, 3, 3)
b2.grid[2][3] = Piece(ELEPHANT, BLACK_SIDE, 3, 2)
assert (3, 2) in b2.get_legal_moves(b2.grid[3][3]), "鼠应能吃象"
b2.grid[3][5] = Piece(ELEPHANT, RED_SIDE, 5, 3)
b2.grid[3][4] = Piece(RAT, BLACK_SIDE, 4, 3)  # 水中鼠
assert (4, 3) not in b2.get_legal_moves(b2.grid[3][5]), "象不能吃鼠"
print("rat-elephant OK")

# 岸上鼠能下水吃水中鼠；水中鼠不能吃岸上象
b2.grid[3][3] = Piece(RAT, RED_SIDE, 3, 3)
assert (4, 3) in b2.get_legal_moves(b2.grid[3][3]), "岸上鼠应能下水吃水中鼠"
b2.grid[3][2] = Piece(ELEPHANT, BLACK_SIDE, 3, 2)
m_land_rat = b2.get_legal_moves(b2.grid[3][3])
assert (3, 2) in m_land_rat, "岸上鼠应能吃岸上象"
print("land/water rat OK")

# 水中鼠不能吃岸上象
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[4][1] = Piece(RAT, RED_SIDE, 1, 4)
b2.grid[4][0] = Piece(ELEPHANT, BLACK_SIDE, 0, 4)
m3 = b2.get_legal_moves(b2.grid[4][1])
assert (0, 4) not in m3, "水中鼠不能吃岸上象"
print("wet rat OK")

# 陷阱
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[7][3] = Piece(LEOPARD, BLACK_SIDE, 3, 7)
b2.grid[6][3] = Piece(RAT, RED_SIDE, 3, 6)
assert (3, 7) in b2.get_legal_moves(b2.grid[6][3]), "陷阱里的豹应能被鼠吃"
print("trap OK")

# 兽穴进出规则
b2.grid = [[None] * BOARD_COLS for _ in range(BOARD_ROWS)]
b2.grid[7][3] = Piece(DOG, RED_SIDE, 3, 7)
assert (3, 8) not in b2.get_legal_moves(b2.grid[7][3]), "红兽不能进红穴"
b2.grid[1][3] = Piece(DOG, RED_SIDE, 3, 1)
assert (3, 0) in b2.get_legal_moves(b2.grid[1][3]), "红兽应能进黑穴"
rec = b2.make_move(b2.grid[1][3], 3, 0)
print("notation:", rec.notation)
assert b2.den_winner() == RED_SIDE
print("den win OK")

# AI 接口
from components.ai import ChessAI
ai = ChessAI(level="medium")
b3 = Board()
m = ai.choose_move(b3, BLACK_SIDE)
print("AI opening move:", m)
assert m is not None
p = b3.get_piece(*m[0])
b3.make_move(p, *m[1])
m2 = ai.choose_move(b3, RED_SIDE)
print("AI reply:", m2)
print("ALL RULES PASS")

# ---------- 反复棋禁令（A->B->A->B 之后才禁 B->A） ----------
b4 = empty_board()
b4.grid[4][3] = Piece(DOG, RED_SIDE, 3, 4)
b4.grid[5][0] = Piece(CAT, BLACK_SIDE, 0, 5)

b4.make_move(b4.grid[4][3], 3, 3)            # 1 红狗 A->B
b4.make_move(b4.grid[5][0], 0, 4)            # 黑猫
b4.make_move(b4.grid[3][3], 3, 4)            # 2 红狗 B->A（允许）
b4.make_move(b4.grid[4][0], 0, 3)            # 黑猫
# 只有两步往返时，A->B 必须仍然允许
moves = b4.get_legal_moves(b4.grid[4][3])
assert (3, 3) in moves, "两步往返后 A->B 应仍然允许"
assert b4._shuttle_forbidden(RED_SIDE) == set()

b4.make_move(b4.grid[4][3], 3, 3)            # 3 红狗 A->B（第三步，形成 A->B->A->B）
b4.make_move(b4.grid[3][0], 0, 2)            # 黑猫
# 现在禁止 B->A
moves = b4.get_legal_moves(b4.grid[3][3])
assert (3, 4) not in moves, "A->B->A->B 之后应禁止 B->A"
assert (3, 2) in moves, "其它方向应允许"
assert not b4.is_legal_move(b4.grid[3][3], 3, 4), "is_legal_move 也应拦截"
# 黑方不受影响
moves_b = b4.get_legal_moves(b4.grid[2][0])
assert (0, 3) in moves_b, "黑方走子不受红方反复棋影响"

# 红方改走别的棋后，最近三步不再构成往返，禁令解除
b4.make_move(b4.grid[3][3], 3, 2)            # 红狗 (3,3)->(3,2)
b4.make_move(b4.grid[2][0], 0, 1)            # 黑猫 (0,2)->(0,1)
b4.make_move(b4.grid[2][3], 3, 1)            # 红狗 (3,2)->(3,1)（非往返）
b4.make_move(b4.grid[1][0], 0, 2)            # 黑猫 (0,1)->(0,2)
assert b4._shuttle_forbidden(RED_SIDE) == set()
# 被动方豁免：棋子正被追击（逃窜）不适用禁令
b5 = empty_board()
b5.grid[4][3] = Piece(DOG, RED_SIDE, 3, 4)
b5.grid[2][3] = Piece(TIGER, BLACK_SIDE, 3, 2)   # 黑虎攻击 (3,3)
b5.grid[0][0] = Piece(CAT, BLACK_SIDE, 0, 0)
b5.make_move(b5.grid[4][3], 3, 3)                # 红狗 A->B（进入被攻击格）
b5.make_move(b5.grid[0][0], 0, 1)                # 黑猫
b5.make_move(b5.grid[3][3], 3, 4)                # 红狗 B->A
b5.make_move(b5.grid[1][0], 1, 1)                # 黑猫（非往返）
b5.make_move(b5.grid[4][3], 3, 3)                # 红狗 A->B（形成反复）
b5.make_move(b5.grid[1][1], 0, 1)                # 黑猫
# 狗在 (3,3) 正被虎追击 -> 被动方 -> 禁令不适用
assert b5._shuttle_forbidden(RED_SIDE) == set(), "被追击的被动方不应被禁"
moves = b5.get_legal_moves(b5.grid[3][3])
assert (3, 4) in moves, "被动方逃子应允许 B->A"
print("passive exemption OK")

# 死局豁免：被形势所逼无其它棋可走时不适用禁令
b6 = empty_board()
b6.grid[3][3] = Piece(DOG, RED_SIDE, 3, 3)
b6.grid[2][3] = Piece(WOLF, RED_SIDE, 3, 2)      # 堵 (3,2)
b6.grid[5][3] = Piece(WOLF, RED_SIDE, 3, 5)      # 堵 (3,5)
b6.grid[2][2] = Piece(WOLF, RED_SIDE, 2, 3)      # 堵 (2,3)
b6.grid[5][0] = Piece(CAT, BLACK_SIDE, 0, 5)
b6.make_move(b6.grid[3][3], 3, 4)                # 红狗 A->B
b6.make_move(b6.grid[5][0], 0, 4)                # 黑猫
b6.make_move(b6.grid[4][3], 3, 3)                # 红狗 B->A
b6.make_move(b6.grid[4][0], 0, 3)                # 黑猫
b6.make_move(b6.grid[3][3], 3, 4)                # 红狗 A->B（形成反复）
b6.make_move(b6.grid[3][0], 0, 2)                # 黑猫
# 狗只剩 (3,4)->(3,3) 可走 -> 死局 -> 禁令不适用
assert b6._shuttle_forbidden(RED_SIDE) == set(), "死局不应被禁"
moves = b6.get_legal_moves(b6.grid[4][3])
assert (3, 3) in moves, "死局时应允许唯一的 B->A"
print("deadlock exemption OK")

print("shuttle rule OK")

# ---------- 悔棋次数上限 ----------
import pygame
pygame.init()
from game import AnimalChessGame
from settings import RED_SIDE as RS, BLACK_SIDE as BS, UNDO_LIMIT

g = AnimalChessGame()
g.is_paused = False
g.text = "GAME IS RUNNING"
g.robot_side = None  # 双人模式，一次一步撤销


# 黑方视角画布坐标是红方镜像（行列翻转）
def mv(c1, c2):
    persp = RS if g.current_turn == RS else BS
    if persp == BS:
        BL2 = 383 + 31
        c1 = (BL2 + (6 - (c1[0] - BL2) // 62) * 62, 110 + (8 - (c1[1] - 110) // 62) * 62 + 31)
        c2 = (BL2 + (6 - (c2[0] - BL2) // 62) * 62, 110 + (8 - (c2[1] - 110) // 62) * 62 + 31)
    g.handle_mouse_click(c1, persp)
    g.handle_mouse_click(c2, RS if g.current_turn == RS else BS)
mv((383+31+4*62, 110+6*62+31), (383+31+4*62, 110+7*62+31))  # 红豹 (4,6)->(4,7)
mv((383+31+0*62, 110+2*62+31), (383+31+0*62, 110+3*62+31))  # 黑鼠 (0,2)->(0,3)
mv((383+31+4*62, 110+7*62+31), (383+31+4*62, 110+6*62+31))  # 红豹 (4,7)->(4,6)
assert len(g.board.history) == 3
g.undo_move(); assert len(g.board.history) == 2 and g.undo_used == 1
g.undo_move(); assert len(g.board.history) == 1 and g.undo_used == 2
g.undo_move(); assert len(g.board.history) == 1 and g.undo_used == 2, "第 3 次悔棋应被拒绝"
print(f"undo limit OK (limit={UNDO_LIMIT})")
g._teardown_windows(); pygame.quit()

print("ALL EXTENDED TESTS PASS")

# ---------- 极限动作警告音 ----------
class _AudioStub:
    def __init__(self):
        self.warnings = 0
    def play_warning(self):
        self.warnings += 1
    def __getattr__(self, name):
        return lambda *a, **k: None

import pygame as _pg
_pg.init()
from game import AnimalChessGame as _Game
from settings import RED_SIDE as _RS, BLACK_SIDE as _BS, UNDO_LIMIT as _LIM

# 1) 反复棋点击 -> 警告音
g2 = _Game()
g2.is_paused = False
g2.text = "GAME IS RUNNING"
g2.robot_side = None
stub = _AudioStub()
g2.audio = stub
BL2 = 383 + 31
def cell2(c, r):
    return (BL2 + c * 62, 110 + r * 62 + 31)
def flip2(pos):
    c = (pos[0] - BL2) // 62
    r = (pos[1] - 110) // 62
    return (BL2 + (6 - c) * 62, 110 + (8 - r) * 62 + 31)

# 红豹 (4,6)->(4,7)  [A->B]
g2.handle_mouse_click(cell2(4, 6), _RS)
g2.handle_mouse_click(cell2(4, 7), _RS)
# 黑鼠 (0,2)->(0,3)
g2.handle_mouse_click(flip2(cell2(0, 2)), _BS)
g2.handle_mouse_click(flip2(cell2(0, 3)), _BS)
# 红豹 (4,7)->(4,6)  [B->A]（两步往返，允许）
g2.handle_mouse_click(cell2(4, 7), _RS)
g2.handle_mouse_click(cell2(4, 6), _RS)
# 黑鼠 (0,3)->(0,2)
g2.handle_mouse_click(flip2(cell2(0, 3)), _BS)
g2.handle_mouse_click(flip2(cell2(0, 2)), _BS)
# 红豹 (4,6)->(4,7)  [A->B]（第三步，形成 A->B->A->B）
g2.handle_mouse_click(cell2(4, 6), _RS)
g2.handle_mouse_click(cell2(4, 7), _RS)
# 黑鼠 (0,2)->(0,3)
g2.handle_mouse_click(flip2(cell2(0, 2)), _BS)
g2.handle_mouse_click(flip2(cell2(0, 3)), _BS)
# 红选中豹并试图 (4,7)->(4,6) = 被禁的 B->A -> 应响警告且不走子
g2.handle_mouse_click(cell2(4, 7), _RS)
h_before = len(g2.board.history)
g2.handle_mouse_click(cell2(4, 6), _RS)
assert stub.warnings == 1, f"反复棋应响 1 次警告, 实际 {stub.warnings}"
assert len(g2.board.history) == h_before, "被禁的反复棋不应走子"
assert g2.selected_piece is not None, "警告后应保持选中"
print("shuttle warning OK")

# 2) 悔棋超限 -> 警告音
h_now = len(g2.board.history)
assert h_now >= 3
w0 = stub.warnings
g2.undo_move(); g2.undo_move()
assert stub.warnings == w0, "前两次悔棋不应警告"
g2.undo_move()
assert stub.warnings == w0 + 1, "第三次悔棋应响警告"
print("undo-limit warning OK")
g2._teardown_windows(); _pg.quit()

print("ALL WARNING TESTS PASS")
