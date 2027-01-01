# 调试悔棋上限测试（临时文件，测完删除）
import pygame
pygame.init()
from game import AnimalChessGame
from settings import RED_SIDE as RS, BLACK_SIDE as BS, UNDO_LIMIT

g = AnimalChessGame()
g.is_paused = False
g.text = "GAME IS RUNNING"
g.robot_side = None

BL = 383 + 31
def cell(c, r):
    return (BL + c * 62, 110 + r * 62 + 31)

def mv(c1, c2, tag):
    persp = RS if g.current_turn == RS else BS
    g.handle_mouse_click(c1, persp)
    sel = g.selected_piece
    print(f"{tag} click1 ({persp}): sel={sel.piece_type if sel else None}@{sel.pos if sel else None} legal={g.legal_moves}")
    g.handle_mouse_click(c2, RS if g.current_turn == RS else BS)
    print(f"{tag} click2: history={len(g.board.history)} turn={g.current_turn}")

mv(cell(4, 6), cell(4, 7), "red leopard")
mv(cell(0, 2), cell(0, 3), "black rat")
mv(cell(4, 7), cell(4, 6), "red leopard back")
print("history:", len(g.board.history), "undo_used:", g.undo_used)
g.undo_move(); print("undo1:", len(g.board.history), g.undo_used)
g.undo_move(); print("undo2:", len(g.board.history), g.undo_used)
g.undo_move(); print("undo3(rejected):", len(g.board.history), g.undo_used)
g._teardown_windows()
pygame.quit()
