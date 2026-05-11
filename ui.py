"""
ui.py – Tải tài nguyên đồ họa và vẽ giao diện Othello bằng Pygame.
"""
from __future__ import annotations
from dataclasses import dataclass

import pygame

from constants import (
    FONT_BOLD, WIDTH, HEIGHT, UI_HEIGHT, UI_BG,
    WHITE_DISK, BLACK_DISK,
    ROWS, COLS,
    HIGHLIGHT_COLOR,
    FONT_REG, FONT_ITAL, FONT_BOLD,
)

# ── Hằng số bố cục bàn cờ (căn chỉnh theo ảnh asset) ─────────────────────────
BOARD_IMG_SIZE = 640
OFFSET_TOP     = 70
OFFSET_BOTTOM  = 81
OFFSET_LEFT    = 78
OFFSET_RIGHT   = 79

SQUARE_WIDTH  = (BOARD_IMG_SIZE - OFFSET_LEFT - OFFSET_RIGHT) / 8.0
SQUARE_HEIGHT = (BOARD_IMG_SIZE - OFFSET_TOP  - OFFSET_BOTTOM) / 8.0
PIECE_W       = int(SQUARE_WIDTH  * 1.5)
PIECE_H       = int(SQUARE_HEIGHT * 1.5)
HINT_W        = int(SQUARE_WIDTH  * 0.85)
HINT_H        = int(SQUARE_HEIGHT * 0.85)

# ── Font ──────────────────────────────────────────────────────────────────────
pygame.font.init()

font_score  = pygame.font.Font(FONT_REG,  36)
font_status = pygame.font.Font(FONT_ITAL, 22)
font_large  = pygame.font.Font(FONT_BOLD,  62)
font_result = pygame.font.Font(FONT_REG,  42)
font_btn    = pygame.font.Font(FONT_REG,  28)

# ── Assets ────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class _Assets:
    """Đóng gói các surface đồ họa cần thiết cho bàn cờ và animation."""
    board:       pygame.Surface
    w2b_frames:  tuple
    b2w_frames:  tuple
    white_piece: pygame.Surface
    black_piece: pygame.Surface


def _load_assets() -> _Assets:
    """Load bàn cờ và spritesheet animation; trả về Assets đã scale."""
    board_img = pygame.image.load("assets/board.png").convert_alpha()
    board_img = board_img.premul_alpha()
    board_img = pygame.transform.smoothscale(board_img, (BOARD_IMG_SIZE, BOARD_IMG_SIZE))

    sheet      = pygame.image.load("assets/piece_animation.png").convert_alpha()
    NUM_FRAMES = 21
    frame_w    = sheet.get_width() // NUM_FRAMES
    frame_h    = sheet.get_height()

    w2b = tuple(
        pygame.transform.smoothscale(
            sheet.subsurface(pygame.Rect(i * frame_w, 0, frame_w, frame_h)),
            (PIECE_W, PIECE_H),
        )
        for i in range(NUM_FRAMES)
    )
    b2w = w2b[::-1]
    return _Assets(board_img, w2b, b2w, white_piece=w2b[0], black_piece=w2b[-1])


_assets: _Assets


def init() -> None:
    """Load assets. Phải gọi sau pygame.display.set_mode() — thường ngay trong main()."""
    global _assets
    _assets = _load_assets()


# ── Helper nội bộ ─────────────────────────────────────────────────────────────
def _blit_centered(win: pygame.Surface, surf: pygame.Surface, cx: int, y: int) -> None:
    """Blit `surf` căn giữa theo trục X tại `cx`, đỉnh tại `y`."""
    win.blit(surf, surf.get_rect(midtop=(cx, y)))


# ── Hàm vẽ ───────────────────────────────────────────────────────────────────
def draw_ui_bar(win, engine, current_turn, status_msg):
    """Vẽ thanh thông tin phía trên: điểm số và trạng thái."""
    pygame.draw.rect(win, UI_BG, (0, 0, WIDTH, UI_HEIGHT))

    white_count = engine.white.bit_count()
    black_count = engine.black.bit_count()

    black_text = font_score.render(
        f"ĐEN: {black_count}", True,
        (150, 150, 150) if current_turn == WHITE_DISK else (255, 255, 255),
    )
    white_text = font_score.render(
        f"TRẮNG: {white_count}", True,
        (150, 150, 150) if current_turn == BLACK_DISK else (255, 255, 255),
    )
    win.blit(black_text, (40, 18))
    win.blit(white_text, (WIDTH - white_text.get_width() - 40, 18))

    if "AI" in status_msg or "mài đao" in status_msg:
        status_color = (255, 215, 0)
    elif "Bỏ lượt" in status_msg or "lượt" in status_msg.lower():
        status_color = (255, 100, 100)
    else:
        status_color = (120, 220, 120)

    status_surf = font_status.render(status_msg, True, status_color)
    _blit_centered(win, status_surf, WIDTH // 2, 68)

    pygame.draw.line(win, (80, 84, 92), (0, UI_HEIGHT - 1), (WIDTH, UI_HEIGHT - 1), 2)


def draw_board(win):
    """Vẽ ảnh bàn cờ."""
    win.blit(_assets.board, (0, UI_HEIGHT), special_flags=pygame.BLEND_PREMULTIPLIED)


def draw_button(win, text, x, y, w, h, mouse_pos, is_click, base_color, hover_color):
    """Vẽ nút bấm có hiệu ứng hover. Trả về True nếu được click trong frame này."""
    rect     = pygame.Rect(x, y, w, h)
    is_hover = rect.collidepoint(mouse_pos)

    pygame.draw.rect(win, hover_color if is_hover else base_color, rect, border_radius=12)
    pygame.draw.rect(win, (255, 255, 255), rect, 2, border_radius=12)

    text_surf = font_btn.render(text, True, (255, 255, 255))
    win.blit(text_surf, text_surf.get_rect(center=rect.center))

    return is_hover and is_click


def draw_menu_button_in_bar(win, mouse_pos, is_click):
    """Nút '< MENU' góc phải dưới UI bar. Trả về True nếu được click."""
    btn_w, btn_h = 90, 28
    return draw_button(
        win, "< MENU",
        WIDTH - btn_w - 12, UI_HEIGHT - btn_h - 8,
        btn_w, btn_h,
        mouse_pos, is_click,
        (65, 68, 78), (95, 98, 110),
    )


def draw_game_over_overlay(win, engine, human_color, mouse_pos, is_click):
    """
    Vẽ overlay bán trong suốt khi ván cờ kết thúc.
    Trả về (replay_clicked: bool, menu_clicked: bool).
    """
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((10, 12, 18, 185))
    win.blit(overlay, (0, 0))

    white_count = engine.white.bit_count()
    black_count = engine.black.bit_count()

    if black_count > white_count:
        winner_disk, result_text, result_color = BLACK_DISK, "ĐEN THẮNG!",   (210, 210, 210)
    elif white_count > black_count:
        winner_disk, result_text, result_color = WHITE_DISK, "TRẮNG THẮNG!", (255, 255, 255)
    else:
        winner_disk, result_text, result_color = None,       "HOA!",         (255, 215,   0)

    if winner_disk == human_color:
        sub_text, sub_color = "Chúc mừng! Bạn đã chiến thắng AI.", (100, 220, 130)
    elif winner_disk is None:
        sub_text, sub_color = "Không ai thắng, không ai thua.",    (220, 200,  80)
    else:
        sub_text, sub_color = "AI đã đánh bại bạn lần này!",       (220, 100, 100)

    # Khung nền
    box_w, box_h = 480, 310
    box_x = WIDTH  // 2 - box_w // 2
    box_y = HEIGHT // 2 - box_h // 2
    box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    box_surf.fill((25, 28, 38, 230))
    pygame.draw.rect(box_surf, (80, 84, 100), (0, 0, box_w, box_h), 2, border_radius=18)
    win.blit(box_surf, (box_x, box_y))

    cx = WIDTH // 2
    _blit_centered(win, font_large.render(result_text, True, result_color),       cx, box_y + 28)
    _blit_centered(win, font_status.render(sub_text, True, sub_color),            cx, box_y + 102)
    _blit_centered(win, font_result.render(
        f"Đen  {black_count}   :   {white_count}  Trắng", True, (200, 200, 200)), cx, box_y + 142)

    pygame.draw.line(win, (80, 84, 100),
                     (box_x + 30, box_y + 196), (box_x + box_w - 30, box_y + 196), 1)

    btn_w, btn_h = 200, 56
    gap    = 18
    left_x = cx - (btn_w * 2 + gap) // 2
    btn_y  = box_y + 216

    replay_clicked = draw_button(win, "CHƠI LẠI", left_x,            btn_y, btn_w, btn_h,
                                 mouse_pos, is_click, (35, 100, 55), (55, 160,  85))
    menu_clicked   = draw_button(win, "VỀ MENU",  left_x + btn_w + gap, btn_y, btn_w, btn_h,
                                 mouse_pos, is_click, (120, 35, 35), (185,  55,  55))

    return replay_clicked, menu_clicked


def draw_disks_and_animations(win, engine, animating_discs, current_frame):
    """Vẽ toàn bộ quân cờ trên bàn, có hỗ trợ animation lật."""
    board = engine.get_board()
    for row in range(ROWS):
        for col in range(COLS):
            cx = OFFSET_LEFT + col * SQUARE_WIDTH + SQUARE_WIDTH / 2
            cy = UI_HEIGHT + OFFSET_TOP + row * SQUARE_HEIGHT + SQUARE_HEIGHT / 2
            draw_x = int(cx - PIECE_W / 2)
            draw_y = int(cy - PIECE_H / 2)

            if (row, col) in animating_discs:
                frames    = _assets.w2b_frames if animating_discs[(row, col)] == "w2b" else _assets.b2w_frames
                frame_idx = min(current_frame, len(frames) - 1)
                win.blit(frames[frame_idx], (draw_x, draw_y))
            else:
                piece = board[row][col]
                if piece == WHITE_DISK:
                    win.blit(_assets.white_piece, (draw_x, draw_y))
                elif piece == BLACK_DISK:
                    win.blit(_assets.black_piece, (draw_x, draw_y))


def draw_hints_and_hover(win, valid_moves, mouse_pos):
    """Vẽ các gợi ý nước đi hợp lệ và hiệu ứng hover chuột."""
    mx, my = mouse_pos

    hover_col     = int((mx - OFFSET_LEFT)            // SQUARE_WIDTH)
    hover_row     = int((my - UI_HEIGHT - OFFSET_TOP) // SQUARE_HEIGHT)
    is_hover_valid = (
        0 <= hover_col < 8 and 0 <= hover_row < 8
        and mx >= OFFSET_LEFT
        and my >= UI_HEIGHT + OFFSET_TOP
    )

    temp_moves = valid_moves
    while temp_moves:
        move        = temp_moves & -temp_moves
        row, col    = divmod(move.bit_length() - 1, 8)
        cx          = OFFSET_LEFT + col * SQUARE_WIDTH  + SQUARE_WIDTH  / 2
        cy          = UI_HEIGHT + OFFSET_TOP + row * SQUARE_HEIGHT + SQUARE_HEIGHT / 2

        if is_hover_valid and row == hover_row and col == hover_col:
            s = pygame.Surface((HINT_W, HINT_H), pygame.SRCALPHA)
            pygame.draw.rect(s, HIGHLIGHT_COLOR, (0, 0, HINT_W, HINT_H), border_radius=10)
            win.blit(s, (int(cx - HINT_W / 2), int(cy - HINT_H / 2)))
        else:
            pygame.draw.circle(win, (50, 200, 50), (int(cx), int(cy)), 6)

        temp_moves &= temp_moves - 1


# ── Helper ───────────────────────────────────────────────────────────────────
def get_positions_from_bitboard(bitboard: int) -> list[tuple[int, int]]:
    """Chuyển bitboard thành list các (row, col)."""
    positions = []
    while bitboard:
        row, col = divmod((bitboard & -bitboard).bit_length() - 1, 8)
        positions.append((row, col))
        bitboard &= bitboard - 1
    return positions
