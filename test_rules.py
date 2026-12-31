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
