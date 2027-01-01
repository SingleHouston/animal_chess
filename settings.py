# 游戏常量配置（斗兽棋 / Animal Chess / Jungle）
DEBUG = False  # 打印双窗口诊断日志（排查问题时改 True）
DUAL_SCREEN = True      # 双棋盘模式：红/黑双方各自正向显示
TWO_WINDOW = True       # 有副屏时：红方主屏、黑方副屏两个独立窗口；无副屏自动退回单屏双棋盘
DEFAULT_LANG = "zh"     # 界面语言: "zh" 中文 / "en" English（游戏内可按 L 或点击 中/EN 按钮切换）
FIXED_MAXIMIZED = True  # 双窗口时红/黑各占一块屏并最大化
GOLDEN_WINDOW = False   # 单窗口(单棋盘)启动：True=黄金分割比例窗口 / False=直接最大化
WINDOW_TOP = True       # 启动窗口显示在屏幕最上方（水平居中）；False 则整体居中
SWAP_SCREENS = False    # 红黑窗口屏幕对调（实际接线/枚举顺序与预期相反时改 True，游戏内按 B 也可切换）
ROBOT_SIDE = 'black'    # 机器人执棋方: None=关闭人机 / 'red' / 'black'（游戏内按 A 切换难度/关闭）
ROBOT_DIFFICULTY = "medium"  # 机器人难度: "easy" 初级(1层) / "medium" 中级(3层) / "hard" 高级(6层+进攻布局评估)
ROBOT_TIMEOUT = 4.0          # 机器人思考超时（秒），超时未出招则用快速走法顶替；无棋可走判负
UNDO_LIMIT = 2               # 每局最多悔棋次数

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (220, 40, 30)
DARK_RED = (160, 20, 15)
GREEN = (0, 200, 80)
YELLOW = (238, 238, 0)
GRAY = (140, 140, 140)
EMPTY_FILLED_COLOR = (50, 50, 50)

# 棋盘与棋子配色
WOOD_LIGHT = (232, 190, 125)
WOOD_DARK = (196, 142, 76)
WOOD_FRAME = (122, 72, 32)
WOOD_LINE = (70, 40, 18)
PIECE_FACE = (246, 222, 176)
PIECE_EDGE = (150, 96, 42)
PIECE_SHADOW = (40, 24, 10)
HIGHLIGHT_COLOR = (255, 230, 60)
LEGAL_DOT_COLOR = (40, 140, 60)
CAPTURE_RING_COLOR = (220, 40, 30)

# 斗兽棋地形配色
RIVER_COLOR = (86, 156, 214)       # 小河水面
RIVER_DEEP = (58, 118, 178)        # 水波纹理
TRAP_COLOR = (150, 70, 30)         # 陷阱标记
DEN_COLOR = (178, 40, 34)          # 兽穴标记

# 游戏区域设置（三栏布局：左玩法面板 | 中间棋盘 | 右侧边栏，左右对称）
LEFT_PANEL_COL = 8    # 左侧玩法说明面板宽度(方块单位)
PLAY_AREA_COL = 14    # 游戏区域宽度(方块单位)
PLAY_AREA_ROW = 20    # 游戏区域高度(方块单位)
SIDEBAR_COL = 8       # 侧边栏宽度(方块单位)
BASE_BLOCK_SIZE = 40  # 基础方块尺寸
CANVAS_WIDTH = (LEFT_PANEL_COL + PLAY_AREA_COL + SIDEBAR_COL) * BASE_BLOCK_SIZE
CANVAS_HEIGHT = PLAY_AREA_ROW * BASE_BLOCK_SIZE
MIN_WINDOW_HEIGHT = 480
MIN_WINDOW_WIDTH = MIN_WINDOW_HEIGHT * CANVAS_WIDTH // CANVAS_HEIGHT

# 棋盘格子设置（斗兽棋在格子内行棋，7 列 x 9 行）
BOARD_COLS = 7
BOARD_ROWS = 9
CELL_SIZE = 62
BOARD_LEFT = (LEFT_PANEL_COL * BASE_BLOCK_SIZE
              + (PLAY_AREA_COL * BASE_BLOCK_SIZE - BOARD_COLS * CELL_SIZE) // 2)
BOARD_TOP = 110
FRAME_PADDING = 20
PIECE_RADIUS = 26

# 玩家（先定义，地形表要引用）
RED_SIDE = 'red'
BLACK_SIDE = 'black'

# 地形（逻辑坐标：黑方在上 row=0，红方在下 row=8）
# 兽穴：黑方 (3,0)，红方 (3,8)
DEN_RED = (3, BOARD_ROWS - 1)
DEN_BLACK = (3, 0)
DENS = {RED_SIDE: DEN_RED, BLACK_SIDE: DEN_BLACK}

# 陷阱：各方兽穴周围三格
TRAPS_RED = frozenset({(2, 8), (4, 8), (3, 7)})
TRAPS_BLACK = frozenset({(2, 0), (4, 0), (3, 1)})
TRAPS = {RED_SIDE: TRAPS_RED, BLACK_SIDE: TRAPS_BLACK}

# 小河：两块 2 列 x 3 行的水域
RIVER_COLS = ((1, 2), (4, 5))
RIVER_ROWS = (3, 4, 5)
RIVER_CELLS = frozenset(
    (c, r) for cols in RIVER_COLS for c in cols for r in RIVER_ROWS
)

# 界面颜色
BACKGROUND_COLOR = BLACK
BORDER_COLOR = WHITE
NOTES_COLOR = RED
SCORE_COLOR = YELLOW

# 棋子类型（类型字符串含战斗力数字，便于排序）
RAT = 'R1'       # 鼠 1
CAT = 'R2'       # 猫 2
DOG = 'R3'       # 狗 3
WOLF = 'R4'      # 狼 4
LEOPARD = 'R5'   # 豹 5
TIGER = 'R6'     # 虎 6
LION = 'R7'      # 狮 7
ELEPHANT = 'R8'  # 象 8

ANIMAL_RANK = {
    RAT: 1, CAT: 2, DOG: 3, WOLF: 4,
    LEOPARD: 5, TIGER: 6, LION: 7, ELEPHANT: 8,
}

PIECE_LABELS = {
    RED_SIDE: {
        RAT: '鼠', CAT: '猫', DOG: '狗', WOLF: '狼',
        LEOPARD: '豹', TIGER: '虎', LION: '狮', ELEPHANT: '象',
    },
    BLACK_SIDE: {
        RAT: '鼠', CAT: '猫', DOG: '狗', WOLF: '狼',
        LEOPARD: '豹', TIGER: '虎', LION: '狮', ELEPHANT: '象',
    },
}

# AI 评估用的子力价值（鼠是大象唯一天敌，战略价值偏高）
PIECE_VALUES = {
    ELEPHANT: 800,
    LION: 700,
    TIGER: 600,
    LEOPARD: 500,
    WOLF: 400,
    DOG: 300,
    CAT: 200,
    RAT: 350,
}

# 游戏指令: (按键, 中文说明, 英文说明)；按键列是鼠标动作时用 (中, 英) 元组
INSTRUCTIONS = [
    (("点击", "Click"), "选择/走子", "Select/Move"),
    ("Enter", "开始/暂停", "Start/Pause"),
    ("U", "悔棋", "Undo Move"),
    ("R", "重新开始", "Restart"),
    ("M", "静音", "Mute"),
    ("L", "语言切换", "Language"),
    ("B", "视角对调", "Swap Views"),
    ("A", "人机/难度", "AI/Level"),
    ("D", "双棋盘切换", "Dual View"),
    ("T", "双窗口切换", "Two Windows"),
    ("ESC", "退出", "Quit"),
]
