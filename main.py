"""
main.py – Điều khiển vòng lặp game, menu, tương tác người chơi và AI cho Othello.
"""

import sys

import numpy as np
import pygame

from constants import WHITE_DISK, BLACK_DISK, FONT_BLACK, FONT_BLACK_ITAL, FONT_BOLD, FONT_BOLD_ITAL, FONT_EXTRABOLD, FONT_EXTRABOLD_ITAL, FONT_DIR, FONT_ITAL, FONT_REG, FONT_LIGHT, FONT_LIGHT_ITAL, FONT_MEDIUM, FONT_MEDIUM_ITAL, FONT_SEMIBOLD, FONT_SEMIBOLD_ITAL, FONT_THIN, FONT_THIN_ITAL, FONT_EXTRABOLD_ITAL
from engine import Engine
import ui
from ui import (
    draw_board,
    draw_disks_and_animations,
    draw_hints_and_hover,
    draw_ui_bar,
    draw_button,
    draw_menu_button_in_bar,
    draw_game_over_overlay,
    get_positions_from_bitboard,
    WIDTH, HEIGHT, UI_HEIGHT, BOARD_IMG_SIZE,
    OFFSET_TOP, OFFSET_BOTTOM, OFFSET_LEFT, OFFSET_RIGHT,
    SQUARE_WIDTH, SQUARE_HEIGHT,
)
import ai

# ==========================================
# KHỞI TẠO PYGAME & CỬA SỔ
# ==========================================
pygame.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("Othello AI")
ui.init()

# ==========================================
# HẰNG SỐ ANIMATION
# ==========================================
NUM_ANIM_FRAMES = 20
ANIMATION_SPEED = 2

# ==========================================
# FONT (khởi tạo một lần tại module level)
# ==========================================
font_title = pygame.font.Font(FONT_BLACK, 62)
font_sub   = pygame.font.Font(FONT_SEMIBOLD, 22)
font_label = pygame.font.Font(FONT_REG, 18)
font_btn   = pygame.font.Font(FONT_REG, 28)

# Trang SELECT – chọn độ khó
font_select_label = pygame.font.Font(FONT_BOLD, 26)
font_select_desc = pygame.font.Font(FONT_BOLD_ITAL, 14)

# Trang MODE – chọn chế độ chơi
font_mode_label = pygame.font.Font(FONT_BLACK, 30)
font_mode_desc = pygame.font.Font(FONT_BOLD_ITAL, 15)
font_mode_icon = pygame.font.Font(FONT_BOLD, 14)

# Training Mode – feedback nước đi
font_fb= pygame.font.Font(FONT_BOLD, 22)

# ==========================================
# CẤU HÌNH ĐỘ KHÓ
# ==========================================
DIFFICULTIES = [
    ("NOOB",         "Người tập làm quen",    0, (28,  98,  55), (48,  150,  85)),
    ("VỪA", "Đã quen với cơ bản",       1, (165,  75,  12), (215, 125,  45)),
    ("KHÓ",        "Người đã có kinh nghiệm", 2, (148,  22,  22), (200,  55,  55)),
    ("ÁC QUỶ",     "Thua là bình thường",    3, (65,    0, 105), (115,  22, 162)),
]


# ==========================================
# HELPER
# ==========================================
def make_window() -> pygame.Surface:
    """Chuyển đổi trạng thái toàn màn hình và trả về surface hiện tại của Pygame."""
    pygame.display.toggle_fullscreen()
    return pygame.display.get_surface()


def get_anim_type(color: int) -> str:
    """Trả về kiểu animation lật quân phù hợp với màu đi vừa thực hiện."""
    return "w2b" if color == BLACK_DISK else "b2w"


# ==========================================
# TRANG 1 – MENU CHÍNH
# ==========================================
def draw_page_menu(win, mouse_pos, is_click, is_fullscreen):
    """Vẽ trang menu chính và trả về hành động người chơi chọn.

    Trả về các giá trị: "PLAY", "EXIT", "FULLSCREEN" hoặc None nếu không có thao tác.
    """
    win.fill((15, 18, 28))
    glow = pygame.Surface((WIDTH, 320), pygame.SRCALPHA)
    glow.fill((30, 40, 70, 120))
    win.blit(glow, (0, 0))

    pygame.draw.line(win, (50, 55, 75), (80, 200),         (WIDTH - 80, 200),         1)
    pygame.draw.line(win, (50, 55, 75), (80, HEIGHT - 90), (WIDTH - 80, HEIGHT - 90), 1)

    title = font_title.render("OTHELLO  AI", True, (255, 215, 0))
    win.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

    sub = font_sub.render("Trò chơi cổ điển - Biến thể Reversi", True, (140, 148, 170))
    win.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 158))

    play_w, play_h = 260, 72
    play_x = WIDTH // 2 - play_w // 2
    play_y = 258
    play_clicked = draw_button(
        win, "CHƠI NGAY", play_x, play_y, play_w, play_h,
        mouse_pos, is_click, (30, 120, 70), (50, 175, 105),
    )

    quit_w, quit_h = 200, 52
    quit_x = WIDTH // 2 - quit_w // 2
    quit_y = play_y + play_h + 26
    quit_clicked = draw_button(
        win, "THOÁT", quit_x, quit_y, quit_w, quit_h,
        mouse_pos, is_click, (90, 22, 22), (155, 45, 45),
    )

    fs_label   = "[ Cửa sổ ]" if is_fullscreen else "[ Toàn màn hình ]"
    fs_w, fs_h = 188, 34
    fs_clicked = draw_button(
        win, fs_label, WIDTH - fs_w - 14, 14, fs_w, fs_h,
        mouse_pos, is_click, (45, 50, 65), (72, 78, 98),
    )

    hint = font_label.render("F11  |  bật / tắt toàn màn hình", True, (75, 80, 100))
    win.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 55))

    if play_clicked: return "PLAY"
    if quit_clicked: return "EXIT"
    if fs_clicked:   return "FULLSCREEN"
    return None


# ==========================================
# TRANG 3 – CHỌN ĐỘ KHÓ
# ==========================================
def draw_page_select(win, mouse_pos, is_click):
    """Vẽ trang chọn độ khó và trả về chỉ số độ khó được chọn.

    Trả về giá trị số nguyên 0-3 tương ứng mức độ, hoặc "BACK" khi bật quay lại.
    """
    win.fill((15, 18, 28))
    glow = pygame.Surface((WIDTH, 260), pygame.SRCALPHA)
    glow.fill((30, 40, 70, 110))
    win.blit(glow, (0, 0))

    pygame.draw.line(win, (50, 55, 75), (80, 178),         (WIDTH - 80, 178),         1)
    pygame.draw.line(win, (50, 55, 75), (80, HEIGHT - 75), (WIDTH - 80, HEIGHT - 75), 1)

    title = font_title.render("CHỌN ĐỘ KHÓ", True, (255, 215, 0))
    win.blit(title, (WIDTH // 2 - title.get_width() // 2, 68))

    sub = font_sub.render("Hãy kiểm tra trình độ của mình với các độ khó của Bot", True, (140, 148, 170))
    win.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 140))

    btn_w, btn_h = 430, 70
    bx      = WIDTH // 2 - btn_w // 2
    start_y = 200
    spacing = 86

    for i, (label, desc, level, base_c, hover_c) in enumerate(DIFFICULTIES):
        by       = start_y + i * spacing
        rect     = pygame.Rect(bx, by, btn_w, btn_h)
        is_hover = rect.collidepoint(mouse_pos)

        pygame.draw.rect(win, hover_c if is_hover else base_c, rect, border_radius=14)
        pygame.draw.rect(win, (255, 255, 255), rect, 2, border_radius=14)

        lbl_surf = font_select_label.render(label, True, (255, 255, 255))
        win.blit(lbl_surf, (bx + 22, by + 10))

        desc_surf = font_select_desc.render(desc, True, (215, 220, 230))
        win.blit(desc_surf, (bx + 22, by + btn_h - desc_surf.get_height() - 10))

        if is_hover and is_click:
            return level

    back_w, back_h = 130, 42
    if draw_button(win, "< Quay lại", 22, HEIGHT - back_h - 20, back_w, back_h,
                   mouse_pos, is_click, (50, 54, 68), (80, 85, 105)):
        return "BACK"

    return None


# ==========================================
# TRANG 2 – CHỌN CHẾ ĐỘ CHƠI
# ==========================================
def draw_page_mode(win, mouse_pos, is_click):
    """Vẽ trang chọn chế độ chơi và trả về hành động tương ứng.

    Có thể trả về "HVH", "HVB", "TRAIN" hoặc "BACK".
    """
    win.fill((15, 18, 28))
    glow = pygame.Surface((WIDTH, 320), pygame.SRCALPHA)
    glow.fill((30, 40, 70, 120))
    win.blit(glow, (0, 0))

    pygame.draw.line(win, (50, 55, 75), (80, 200),         (WIDTH - 80, 200),         1)
    pygame.draw.line(win, (50, 55, 75), (80, HEIGHT - 90), (WIDTH - 80, HEIGHT - 90), 1)

    title = font_title.render("CHẾ ĐỘ CHƠI", True, (255, 215, 0))
    win.blit(title, (WIDTH // 2 - title.get_width() // 2, 75))

    sub = font_sub.render("Chọn đối thủ của bạn", True, (140, 148, 170))
    win.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 152))

    btn_w, btn_h = 260, 200
    gap     = 28
    total_w = btn_w * 2 + gap
    left_x  = WIDTH // 2 - total_w // 2
    by      = 220

    modes = [
        ("NGƯỜI\nVS NGƯỜI", "Hai người chơi\ntrên cùng một máy",          "HVH", (28,  80, 140), (45,  120, 195)),
        ("NGƯỜI\nVS BOT",   "Bạn đối đầu với\nAI đã chọn",   "HVB", (100, 35, 100), (155,  55, 155)),
    ]

    for i, (label, desc, action, base_c, hover_c) in enumerate(modes):
        bx       = left_x + i * (btn_w + gap)
        rect     = pygame.Rect(bx, by, btn_w, btn_h)
        is_hover = rect.collidepoint(mouse_pos)

        pygame.draw.rect(win, hover_c if is_hover else base_c, rect, border_radius=18)
        pygame.draw.rect(win, (200, 205, 220), rect, 2, border_radius=18)

        icon_y  = by + 32
        icon_cx = bx + btn_w // 2

        if action == "HVH":
            pygame.draw.circle(win, (220, 220, 220), (icon_cx - 22, icon_y), 18)
            pygame.draw.circle(win, (30,  30,  30),  (icon_cx + 22, icon_y), 18)
            pygame.draw.circle(win, (180, 180, 180), (icon_cx - 22, icon_y), 18, 2)
            pygame.draw.circle(win, (100, 100, 100), (icon_cx + 22, icon_y), 18, 2)
        else:  # HVB
            pygame.draw.circle(win, (220, 220, 220), (icon_cx - 22, icon_y), 18)
            pygame.draw.circle(win, (180, 180, 180), (icon_cx - 22, icon_y), 18, 2)
            pygame.draw.circle(win, (160, 100, 200), (icon_cx + 22, icon_y), 18)
            pygame.draw.circle(win, (120,  60, 160), (icon_cx + 22, icon_y), 18, 2)
            ai_surf = font_mode_icon.render("AI", True, (255, 255, 255))
            win.blit(ai_surf, (icon_cx + 22 - ai_surf.get_width()  // 2,
                               icon_y      - ai_surf.get_height() // 2))

        for j, line in enumerate(label.split("\n")):
            ls = font_mode_label.render(line, True, (255, 255, 255))
            win.blit(ls, (icon_cx - ls.get_width() // 2, by + 72 + j * 36))

        for j, dl in enumerate(desc.split("\n")):
            ds = font_mode_desc.render(dl, True, (200, 210, 225))
            win.blit(ds, (icon_cx - ds.get_width() // 2, by + btn_h - 52 + j * 18))

        if is_hover and is_click:
            return action

    # --- NÚT CHẾ ĐỘ LUYỆN TẬP ---
    train_w = total_w
    train_h = 70
    train_x = left_x
    train_y = by + btn_h + 20
    rect_train     = pygame.Rect(train_x, train_y, train_w, train_h)
    is_hover_train = rect_train.collidepoint(mouse_pos)

    pygame.draw.rect(win, (50, 175, 105) if is_hover_train else (30, 120, 70), rect_train, border_radius=18)
    pygame.draw.rect(win, (200, 205, 220), rect_train, 2, border_radius=18)

    lbl_train = font_mode_label.render("LUYỆN TẬP (Undo & Đánh giá)", True, (255, 255, 255))
    win.blit(lbl_train, (train_x + train_w // 2 - lbl_train.get_width() // 2, train_y + 10))

    desc_train = font_mode_desc.render(
        "Chơi với Bot, được phép đi lại và nhận đánh giá cho mỗi nước đi",
        True, (215, 225, 235),
    )
    win.blit(desc_train, (train_x + train_w // 2 - desc_train.get_width() // 2, train_y + 42))

    if is_hover_train and is_click:
        return "TRAIN"

    back_w, back_h = 130, 42
    if draw_button(win, "< Quay lại", 22, HEIGHT - back_h - 20, back_w, back_h,
                   mouse_pos, is_click, (50, 54, 68), (80, 85, 105)):
        return "BACK"

    return None


# ==========================================
# VÒNG LẶP GAME CHÍNH
# ==========================================
def main():
    """Khởi chạy vòng lặp chính của trò chơi Othello và xử lý toàn bộ trạng thái.

    Hàm main chịu trách nhiệm chuyển giữa các trang menu, xử lý sự kiện chuột,
    cập nhật trạng thái AI/Người chơi và điều khiển animation.
    """
    global WIN
    clock = pygame.time.Clock()

    PAGE          = "MENU"
    is_fullscreen = False

    VS_AI         = True
    TRAINING_MODE = False
    AI_LEVEL      = 1
    HUMAN_COLOR   = BLACK_DISK
    AI_COLOR      = WHITE_DISK

    engine          = Engine()
    current_turn    = BLACK_DISK
    status_msg      = "Lượt của bạn!"
    game_over       = False
    show_pass_msg   = False
    pass_timer      = 0
    is_animating    = False
    animating_discs = {}
    anim_frame      = 0
    frame_counter   = 0

    # Lịch sử & đánh giá (Training Mode)
    move_history   = []
    feedback_msg   = ""
    feedback_color = (255, 255, 255)

    def reset_game():
        nonlocal engine, current_turn, status_msg, game_over
        nonlocal show_pass_msg, pass_timer, is_animating, animating_discs, anim_frame, frame_counter
        nonlocal move_history, feedback_msg
        engine          = Engine()
        current_turn    = BLACK_DISK
        status_msg      = "Lượt của bạn!"
        game_over       = False
        show_pass_msg   = False
        pass_timer      = 0
        is_animating    = False
        anim_frame      = 0
        frame_counter   = 0
        animating_discs = {}
        move_history.clear()
        feedback_msg    = ""

    running = True
    while running:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        is_click  = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                is_fullscreen = not is_fullscreen
                WIN = make_window()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                is_click = True

        # ==========================================
        # TRANG 1: MENU CHÍNH
        # ==========================================
        if PAGE == "MENU":
            action = draw_page_menu(WIN, mouse_pos, is_click, is_fullscreen)
            if action == "PLAY":
                PAGE = "MODE"
            elif action == "EXIT":
                running = False
            elif action == "FULLSCREEN":
                is_fullscreen = not is_fullscreen
                WIN = make_window()
            pygame.display.update()

        # ==========================================
        # TRANG 2: CHỌN CHẾ ĐỘ
        # ==========================================
        elif PAGE == "MODE":
            result = draw_page_mode(WIN, mouse_pos, is_click)
            if result == "BACK":
                PAGE = "MENU"
            elif result == "HVH":
                VS_AI = False
                TRAINING_MODE = False
                reset_game()
                PAGE = "PLAYING"
            elif result == "HVB":
                VS_AI = True
                TRAINING_MODE = False
                PAGE = "SELECT"
            elif result == "TRAIN":
                VS_AI = True
                TRAINING_MODE = True
                PAGE = "SELECT"
            pygame.display.update()

        # ==========================================
        # TRANG 3: CHỌN ĐỘ KHÓ
        # ==========================================
        elif PAGE == "SELECT":
            result = draw_page_select(WIN, mouse_pos, is_click)
            if result == "BACK":
                PAGE = "MODE"
            elif isinstance(result, int):
                AI_LEVEL = result
                reset_game()
                PAGE = "PLAYING"
            pygame.display.update()

        # ==========================================
        # TRANG 4: CHƠI
        # ==========================================
        elif PAGE == "PLAYING":
            # --- Phase A: Cập nhật animation ---
            if is_animating:
                frame_counter += 1
                if frame_counter >= ANIMATION_SPEED:
                    anim_frame   += 1
                    frame_counter = 0

                if anim_frame >= NUM_ANIM_FRAMES:
                    is_animating    = False
                    animating_discs = {}
                    current_turn    = -current_turn
                    if not game_over:
                        if VS_AI:
                            status_msg = "AI đang suy nghĩ..." if current_turn == AI_COLOR else "Lượt của bạn!"
                        else:
                            status_msg = "Lượt quân ĐEN!" if current_turn == BLACK_DISK else "Lượt quân TRẮNG!"

                WIN.fill((15, 18, 28))
                draw_ui_bar(WIN, engine, current_turn, status_msg)
                draw_board(WIN)
                draw_disks_and_animations(WIN, engine, animating_discs, min(anim_frame, NUM_ANIM_FRAMES))
                pygame.display.update()
                continue

            # --- Phase B: Logic game ---
            valid_moves_cur = engine.get_valid_moves(current_turn)
            valid_moves_opp = engine.get_valid_moves(-current_turn)

            if not valid_moves_cur and not valid_moves_opp:
                if not game_over:
                    game_over  = True
                    wc, bc     = engine.white.bit_count(), engine.black.bit_count()
                    status_msg = "ĐEN THẮNG!" if bc > wc else "TRẮNG THẮNG!" if wc > bc else "HOA!"

            elif not valid_moves_cur and not game_over:
                if not show_pass_msg:
                    if VS_AI:
                        player_name = "Bạn" if current_turn == HUMAN_COLOR else "AI"
                    else:
                        player_name = "Đen" if current_turn == BLACK_DISK else "Trắng"
                    status_msg    = f"{player_name} không có nước đi. Bỏ lượt!"
                    show_pass_msg = True
                    pass_timer    = pygame.time.get_ticks()

                if pygame.time.get_ticks() - pass_timer > 1500:
                    current_turn  = -current_turn
                    show_pass_msg = False
                    if VS_AI:
                        status_msg = "AI đang suy nghĩ..." if current_turn == AI_COLOR else "Lượt của bạn!"
                    else:
                        status_msg = "Lượt quân ĐEN!" if current_turn == BLACK_DISK else "Lượt quân TRẮNG!"

            human_turn = (not VS_AI) or (current_turn == HUMAN_COLOR)

            # --- HUMAN CLICK ---
            if is_click and human_turn and not game_over and not show_pass_msg:
                mx, my = mouse_pos
                in_board = (OFFSET_LEFT <= mx <= BOARD_IMG_SIZE - OFFSET_RIGHT and
                            UI_HEIGHT + OFFSET_TOP <= my <= HEIGHT - OFFSET_BOTTOM)
                if in_board:
                    col = int((mx - OFFSET_LEFT)            // SQUARE_WIDTH)
                    row = int((my - UI_HEIGHT - OFFSET_TOP) // SQUARE_HEIGHT)
                    if 0 <= col < 8 and 0 <= row < 8:
                        move_bit = 1 << (row * 8 + col)
                        if move_bit & valid_moves_cur:
                            # --- ĐÁNH GIÁ NƯỚC ĐI (TRAINING MODE) ---
                            if TRAINING_MODE:
                                move_history.append((engine.white, engine.black, current_turn))
                                ai.tt_cache.clear()
                                scores     = {}
                                temp_moves = valid_moves_cur
                                while temp_moves:
                                    m           = temp_moves & -temp_moves
                                    temp_moves &= temp_moves - 1

                                    tw, tb = engine.white, engine.black
                                    flips  = engine.get_flips(m, current_turn)
                                    if current_turn == WHITE_DISK:
                                        tw ^= m | flips; tb ^= flips
                                    else:
                                        tb ^= m | flips; tw ^= flips

                                    # Simulate Minimax Depth 2 (Khá nhanh và chính xác)
                                    scores[m] = ai.minimax(engine, tw, tb, -np.inf, np.inf,
                                                           False, current_turn, 2, 2)

                                best_score    = max(scores.values())
                                chosen_score  = scores[move_bit]
                                sorted_scores = sorted(scores.values(), reverse=True)

                                if chosen_score == best_score:
                                    if len(sorted_scores) > 1 and best_score - sorted_scores[1] >= 40:
                                        feedback_msg   = "Thiên tài! ✨"
                                        feedback_color = (0, 255, 255)    # Xanh lơ (Cyan)
                                    else:
                                        feedback_msg   = "Tốt! ✔️"
                                        feedback_color = (100, 255, 100)  # Xanh lá
                                elif best_score - chosen_score <= 25:
                                    feedback_msg   = "Ổn. 👍"
                                    feedback_color = (255, 255, 100)      # Vàng
                                else:
                                    feedback_msg   = "Tệ! ❌"
                                    feedback_color = (255, 100, 100)      # Đỏ

                            flips_mask        = engine.get_flips(move_bit, current_turn)
                            flipped_positions = get_positions_from_bitboard(flips_mask)
                            engine.make_move(move_bit, current_turn)
                            animating_discs = {pos: get_anim_type(current_turn) for pos in flipped_positions}
                            is_animating    = True
                            anim_frame      = 0
                            frame_counter   = 0
                            status_msg      = "Chờ tí, AI đang mài dao..." if VS_AI else "Đang lật quân..."

            # --- Phase C: Render ---
            WIN.fill((15, 18, 28))
            draw_ui_bar(WIN, engine, current_turn, status_msg)

            # Nút UNDO (Training Mode)
            if TRAINING_MODE and human_turn and not is_animating and not game_over and not show_pass_msg:
                undo_clicked = draw_button(WIN, "HOÀN TÁC", 20, 75, 80, 32,
                                           mouse_pos, is_click, (180, 100, 50), (220, 130, 70))
                if undo_clicked and move_history:
                    tw, tb, turn = move_history.pop()
                    if VS_AI and turn != current_turn and move_history:
                        # Pop 2 lần để roll back qua lượt của Bot, về lại lượt của Human
                        tw, tb, turn = move_history.pop()
                    engine.white, engine.black, current_turn = tw, tb, turn
                    feedback_msg = ""
                    game_over    = False

            draw_board(WIN)
            if human_turn and not game_over and not show_pass_msg and not is_animating:
                draw_hints_and_hover(WIN, valid_moves_cur, mouse_pos)
            draw_disks_and_animations(WIN, engine, animating_discs, 0)

            # Feedback box (Training Mode)
            if TRAINING_MODE and feedback_msg:
                fb_surf = font_fb.render(feedback_msg, True, feedback_color)
                fb_rect = fb_surf.get_rect(center=(WIDTH // 2, HEIGHT - 35))
                bg_rect = fb_rect.inflate(40, 16)

                s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
                s.fill((0, 0, 0, 180))
                WIN.blit(s, bg_rect.topleft)
                pygame.draw.rect(WIN, feedback_color, bg_rect, 2, border_radius=8)
                WIN.blit(fb_surf, fb_rect.topleft)

            if game_over:
                replay_clicked, menu_clicked = draw_game_over_overlay(WIN, engine, HUMAN_COLOR,
                                                                       mouse_pos, is_click)
                if replay_clicked:
                    reset_game()
                elif menu_clicked:
                    PAGE = "MENU"
            else:
                if draw_menu_button_in_bar(WIN, mouse_pos, is_click):
                    PAGE = "MENU"

            pygame.display.update()

            # --- Phase D: AI suy nghĩ ---
            if VS_AI and current_turn == AI_COLOR and not game_over and not show_pass_msg and not is_animating:
                pygame.event.pump()

                if TRAINING_MODE:
                    move_history.append((engine.white, engine.black, current_turn))

                best_move = ai.find_best_move_minimax(engine, engine.white, engine.black,
                                                      AI_COLOR, level=AI_LEVEL)
                if best_move:
                    flips_mask        = engine.get_flips(best_move, AI_COLOR)
                    flipped_positions = get_positions_from_bitboard(flips_mask)
                    engine.make_move(best_move, AI_COLOR)
                    animating_discs = {pos: get_anim_type(AI_COLOR) for pos in flipped_positions}
                    is_animating    = True
                    anim_frame      = 0
                    frame_counter   = 0

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
