"""
constants.py – Định nghĩa các hằng số cứng cho layout, màu sắc, font và bitboard Othello.
"""
import numpy as np

# ── Kích thước màn hình ───────────────────────────────────────────────────────
UI_HEIGHT   = 120
ROWS        = 8
COLS        = 8
SQUARE_SIZE = 80
BOARD_SIZE  = SQUARE_SIZE * ROWS
WIDTH       = BOARD_SIZE
HEIGHT      = BOARD_SIZE + UI_HEIGHT

# ── Màu sắc ───────────────────────────────────────────────────────────────────
BG_COLOR        = (34, 139, 34)
GRID_COLOR      = (20,  50, 20)
UI_BG           = (40,  44, 52)
WHITE           = (240, 240, 240)
BLACK           = (20,  20,  20)
HIGHLIGHT_COLOR = (255, 215,  0, 100)   # alpha 100 – khớp với draw_hints_and_hover
HINT_COLOR      = (  0, 255,  0, 100)

# ── Font paths ────────────────────────────────────────────────────────────────
FONT_DIR = "assets/Elms_Sans"

# Regular styles
FONT_THIN        = f"{FONT_DIR}/ElmsSans-Thin.ttf"
FONT_LIGHT       = f"{FONT_DIR}/ElmsSans-Light.ttf"
FONT_REG         = f"{FONT_DIR}/ElmsSans-Regular.ttf"
FONT_MEDIUM      = f"{FONT_DIR}/ElmsSans-Medium.ttf"
FONT_SEMIBOLD    = f"{FONT_DIR}/ElmsSans-SemiBold.ttf"
FONT_BOLD        = f"{FONT_DIR}/ElmsSans-Bold.ttf"
FONT_EXTRABOLD   = f"{FONT_DIR}/ElmsSans-ExtraBold.ttf"
FONT_BLACK       = f"{FONT_DIR}/ElmsSans-Black.ttf"

# Italic styles
FONT_THIN_ITAL      = f"{FONT_DIR}/ElmsSans-ThinItalic.ttf"
FONT_LIGHT_ITAL     = f"{FONT_DIR}/ElmsSans-LightItalic.ttf"
FONT_ITAL           = f"{FONT_DIR}/ElmsSans-Italic.ttf"
FONT_MEDIUM_ITAL    = f"{FONT_DIR}/ElmsSans-MediumItalic.ttf"
FONT_SEMIBOLD_ITAL  = f"{FONT_DIR}/ElmsSans-SemiBoldItalic.ttf"
FONT_BOLD_ITAL      = f"{FONT_DIR}/ElmsSans-BoldItalic.ttf"
FONT_EXTRABOLD_ITAL = f"{FONT_DIR}/ElmsSans-ExtraBoldItalic.ttf"
FONT_BLACK_ITAL     = f"{FONT_DIR}/ElmsSans-BlackItalic.ttf"

# ── Giá trị quân cờ ──────────────────────────────────────────────────────────
EMPTY      =  0
BLACK_DISK =  1
WHITE_DISK = -1

# ── Góc & ô nguy hiểm (bitboard masks) ───────────────────────────────────────
CORNER_TL = 1 << 0
CORNER_TR = 1 << 7
CORNER_BL = 1 << 56
CORNER_BR = 1 << 63

ADJ_TL = (1 << 1) | (1 << 8)  | (1 << 9)
ADJ_TR = (1 << 6) | (1 << 14) | (1 << 15)
ADJ_BL = (1 << 48)| (1 << 49) | (1 << 57)
ADJ_BR = (1 << 54)| (1 << 55) | (1 << 62)

ALL_CORNERS = CORNER_TL | CORNER_TR | CORNER_BL | CORNER_BR
ALL_DANGERS = ADJ_TL    | ADJ_TR    | ADJ_BL    | ADJ_BR

# ── Ma trận đánh giá vị trí ───────────────────────────────────────────────────
EVALUATION_MATRIX = np.array([
    [100, -20,  10,  5,  5,  10, -20, 100],
    [-20, -50,  -2, -2, -2,  -2, -50, -20],
    [ 10,  -2,   5,  1,  1,   5,  -2,  10],
    [  5,  -2,   1,  0,  0,   1,  -2,   5],
    [  5,  -2,   1,  0,  0,   1,  -2,   5],
    [ 10,  -2,   5,  1,  1,   5,  -2,  10],
    [-20, -50,  -2, -2, -2,  -2, -50, -20],
    [100, -20,  10,  5,  5,  10, -20, 100],])
