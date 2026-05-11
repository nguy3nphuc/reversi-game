"""
ai.py – Thuật toán AI cho Othello/Reversi, bao gồm đánh giá nước đi và minimax alpha-beta.
"""
import numpy as np
from constants import (
    EVALUATION_MATRIX,
    WHITE_DISK,
    BLACK_DISK,
    CORNER_BL,
    CORNER_BR,
    CORNER_TL,
    CORNER_TR,
    ALL_CORNERS,
    ADJ_BL,
    ADJ_BR,
    ADJ_TL,
    ADJ_TR,
    ALL_DANGERS,
)

# tt table flags
EXACT = 0
LOWERBOUND = 1
UPPERBOUND = 2

"""
Bot Level:
    0: Eazy
    1: Intermidiate
    2: Hard
    3: Devil
"""

tt_cache = {}


def boltzmann_select(move_scores, temperature):
    """Chọn nước đi từ danh sách theo phân phối Boltzmann.

    move_scores: danh sách (move, score).
    temperature: tham số điều khiển độ ngẫu nhiên.
    """
    moves, scores = zip(*move_scores)
    scores = np.array(scores, dtype=float)
    scores -= scores.max()
    probs = np.exp(scores / temperature)
    probs /= probs.sum()
    idx = np.random.choice(len(moves), p=probs)
    return moves[idx]


def get_ordered_moves(valid_moves, color, white_bits, black_bits):
    """Sắp xếp nước đi hợp lệ theo độ ưu tiên để tăng tốc cắt alpha-beta.

    Thứ tự ưu tiên: góc và ô an toàn, rồi ô bình thường, sau cùng ô nguy hiểm.
    """
    ordered_moves = []
    my_bits = white_bits if color == WHITE_DISK else black_bits

    # ==========================================
    # 1. DYNAMIC MASKS
    # ==========================================
    current_dangers = ALL_DANGERS
    safe_adjacents = 0

    # Change adjacents to corners that have been taken to safe zones
    if my_bits & CORNER_TL:
        current_dangers &= ~ADJ_TL
        safe_adjacents |= ADJ_TL
    if my_bits & CORNER_TR:
        current_dangers &= ~ADJ_TR
        safe_adjacents |= ADJ_TR
    if my_bits & CORNER_BL:
        current_dangers &= ~ADJ_BL
        safe_adjacents |= ADJ_BL
    if my_bits & CORNER_BR:
        current_dangers &= ~ADJ_BR
        safe_adjacents |= ADJ_BR

    # ==========================================
    # 2. BÓC THÙNG VIP (Góc + Ô kề góc an toàn)
    # ==========================================
    vip_mask = ALL_CORNERS | safe_adjacents
    vips = valid_moves & vip_mask
    while vips:
        move = vips & -vips
        ordered_moves.append(move)
        vips &= vips - 1

    # ==========================================
    # 3. BÓC THÙNG NORMALS VÀ SORT BẰNG matrix score
    # ==========================================
    normals = valid_moves & ~(vip_mask | current_dangers)
    normal_moves = []

    while normals:
        move = normals & -normals

        # Lấy điểm Ma trận
        index = move.bit_length() - 1
        row, col = index // 8, index % 8
        matrix_score = EVALUATION_MATRIX[row][col]

        normal_moves.append((move, matrix_score))
        normals &= normals - 1

    # Sort giảm dần theo điểm
    normal_moves.sort(key=lambda x: x[1], reverse=True)
    ordered_moves.extend(move[0] for move in normal_moves)

    # ==========================================
    # 4. BÓC THÙNG BÃI MÌN
    # ==========================================
    dangers = valid_moves & current_dangers
    while dangers:
        move = dangers & -dangers
        ordered_moves.append(move)
        dangers &= dangers - 1

    return ordered_moves


def evaluate(engine, white_bits, black_bits, color, level):
    """Đánh giá điểm thế cờ cho màu `color` theo mức AI `level`.

    Trả về một số thực càng lớn càng có lợi cho màu đang xét.
    """
    occupied = white_bits | black_bits
    total_disks = occupied.bit_count()
    empty_count = 64 - total_disks

    lategame_weight = total_disks / 64
    earlygame_weight = 1 - lategame_weight

    ally_disks = (white_bits if color == WHITE_DISK else black_bits).bit_count()
    opp_disks = total_disks - ally_disks

    if empty_count == 0:
        return (ally_disks - opp_disks) * 10000

    # =========================================================
    # Tinh disk score
    # =========================================================
    disk_score = (ally_disks - opp_disks) * 10

    if level == 0:
        return disk_score

    # =========================================================
    # Tinh diem matrix score dua tren diem ma tran dong (dynamic matrix_score)
    # =========================================================
    matrix_score = 0

    safe_adjacents_white = 0
    safe_adjacents_black = 0

    # Change adjacents to corners that have been taken to safe zones
    if white_bits & CORNER_TL:
        safe_adjacents_white |= ADJ_TL
    elif black_bits & CORNER_TL:
        safe_adjacents_black |= ADJ_TL

    if white_bits & CORNER_TR:
        safe_adjacents_white |= ADJ_TR
    elif black_bits & CORNER_TR:
        safe_adjacents_black |= ADJ_TR

    if white_bits & CORNER_BL:
        safe_adjacents_white |= ADJ_BL
    elif black_bits & CORNER_BL:
        safe_adjacents_black |= ADJ_BL

    if white_bits & CORNER_BR:
        safe_adjacents_white |= ADJ_BR
    elif black_bits & CORNER_BR:
        safe_adjacents_black |= ADJ_BR

    temp_occupied = occupied

    while temp_occupied:
        disk = temp_occupied & -temp_occupied
        index = disk.bit_length() - 1
        row, col = index // 8, index % 8
        base_score = EVALUATION_MATRIX[row][col]

        if white_bits & disk:
            if disk & safe_adjacents_white:
                score = abs(base_score)
            else:
                score = base_score
            matrix_score += score if color == WHITE_DISK else -score

        elif black_bits & disk:
            if disk & safe_adjacents_black:
                score = abs(base_score)
            else:
                score = base_score
            matrix_score += score if color == BLACK_DISK else -score

        temp_occupied &= temp_occupied - 1

    # =========================================================
    # Tinh diem mobility
    # =========================================================
    my_moves = engine.get_valid_moves(color, white_bits, black_bits).bit_count()
    opp_moves = engine.get_valid_moves(-color, white_bits, black_bits).bit_count()
    mobility_score = (my_moves - opp_moves) * 10

    if level == 1:
        return (
            earlygame_weight * (matrix_score + mobility_score)
            + lategame_weight * disk_score
        )

    # =========================================================
    # TÍNH ĐIỂM QUÂN LỘ DIỆN (FRONTIER DISCS)
    # =========================================================
    # 1. Tìm tất cả ô trống
    empty = ~occupied & 0xFFFFFFFFFFFFFFFF

    adjacents_to_empty = (
        ((empty << 1) & 0xFEFEFEFEFEFEFEFE)  # look sang o ben Trái
        | ((empty >> 1) & 0x7F7F7F7F7F7F7F7F)  # Phải
        | (empty << 8)  # Lên
        | (empty >> 8)  # Xuống
        | ((empty << 7) & 0x7F7F7F7F7F7F7F7F)  # Chéo trên-phải
        | ((empty >> 7) & 0xFEFEFEFEFEFEFEFE)  # Chéo dưới-trái
        | ((empty << 9) & 0xFEFEFEFEFEFEFEFE)  # Chéo dưới-phải
        | ((empty >> 9) & 0x7F7F7F7F7F7F7F7F)  # Chéo trên-trái
    )

    white_frontiers = white_bits & adjacents_to_empty
    black_frontiers = black_bits & adjacents_to_empty

    ally_frontiers_count = (
        white_frontiers if color == WHITE_DISK else black_frontiers
    ).bit_count()
    opp_frontiers_count = (
        white_frontiers if color == BLACK_DISK else black_frontiers
    ).bit_count()

    frontier_score = (opp_frontiers_count - ally_frontiers_count) * 10

    final_score = (
        earlygame_weight * (matrix_score + mobility_score + frontier_score)
        + lategame_weight * disk_score
    )

    return final_score


def minimax(
    engine, white_bits, black_bits, alpha, beta, is_maximizing, color, depth, level
):
    """Áp dụng minimax alpha-beta để tính điểm tốt nhất cho trạng thái hiện tại.

    depth: độ sâu tìm kiếm còn lại.
    level: mức độ AI để điều chỉnh trọng số đánh giá.
    """
    # Save the original alpha, beta
    original_alpha = alpha
    original_beta = beta

    # Save the current position
    state_key = (white_bits, black_bits, is_maximizing)

    # ==========================================
    # 1. READ CACHE: Nếu đã từng tính rồi thì lấy ra xài!
    # ==========================================
    if state_key in tt_cache:
        cached_depth, cached_score, flag = tt_cache[state_key]

        # Chỉ dùng Cache nếu độ sâu lúc lưu lớn hơn hoặc bằng độ sâu hiện tại cần tìm
        if cached_depth >= depth:
            if flag == EXACT:
                return cached_score
            elif flag == LOWERBOUND:
                alpha = max(alpha, cached_score)
            elif flag == UPPERBOUND:
                beta = min(beta, cached_score)

            # Nếu lôi alpha/beta trong cache ra mà nó tạo ra điểm cắt tỉa thì cắt luôn!
            if alpha >= beta:
                return cached_score

    # Base case
    if depth == 0:
        return evaluate(engine, white_bits, black_bits, color, level)

    current_turn_color = color if is_maximizing else -color
    valid_moves = engine.get_valid_moves(current_turn_color, white_bits, black_bits)
    if not valid_moves:
        opp_color = -current_turn_color
        opp_moves = engine.get_valid_moves(opp_color, white_bits, black_bits)

        if not opp_moves:
            return evaluate(engine, white_bits, black_bits, color, level)
        else:
            return minimax(
                engine,
                white_bits,
                black_bits,
                alpha,
                beta,
                not is_maximizing,
                color,
                depth - 1,
                level,
            )

    ordered_moves = get_ordered_moves(valid_moves, color, white_bits, black_bits)

    if is_maximizing:
        best_score = -np.inf

        for move in ordered_moves:
            temp_white = white_bits
            temp_black = black_bits
            current_turn_color = color if is_maximizing else -color
            flips = engine.get_flips(move, current_turn_color, temp_white, temp_black)

            # Xu ly logic ham
            if current_turn_color == WHITE_DISK:
                temp_white ^= move | flips
                temp_black ^= flips
            elif current_turn_color == BLACK_DISK:
                temp_black ^= move | flips
                temp_white ^= flips

            score = minimax(
                engine,
                temp_white,
                temp_black,
                alpha,
                beta,
                False,
                color,
                depth - 1,
                level,
            )

            best_score = max(best_score, score)

            alpha = max(best_score, alpha)
            if beta <= alpha:
                break

        # ==========================================
        # WRITE CACHE
        # ==========================================
        if best_score <= original_alpha:
            flag = UPPERBOUND
        elif best_score >= beta:
            flag = LOWERBOUND
        else:
            flag = EXACT

        tt_cache[state_key] = (depth, best_score, flag)

        return best_score

    else:
        worst_score = np.inf

        for move in ordered_moves:
            temp_white = white_bits
            temp_black = black_bits
            current_turn_color = color if is_maximizing else -color
            flips = engine.get_flips(move, current_turn_color, temp_white, temp_black)

            # Xu ly logic ham
            if current_turn_color == WHITE_DISK:
                temp_white ^= move | flips
                temp_black ^= flips
            elif current_turn_color == BLACK_DISK:
                temp_black ^= move | flips
                temp_white ^= flips

            score = minimax(
                engine,
                temp_white,
                temp_black,
                alpha,
                beta,
                True,
                color,
                depth - 1,
                level,
            )

            worst_score = min(worst_score, score)

            beta = min(worst_score, beta)
            if beta <= alpha:
                break

        # ==========================================
        # WRITE CACHE
        # ==========================================
        # Lưu ý nhánh Min dùng worst_score và so sánh ngược lại
        if worst_score <= alpha:  # Cắt tỉa Alpha
            flag = UPPERBOUND
        elif worst_score >= original_beta:  # Không cải thiện được Beta gốc
            flag = LOWERBOUND
        else:
            flag = EXACT

        tt_cache[state_key] = (depth, worst_score, flag)

        return worst_score


def find_best_move_minimax(engine, white_bits, black_bits, color, level):
    """Tìm nước đi tốt nhất cho AI bằng minimax alpha-beta và đánh giá heuristics.

    Trả về nước đi dưới dạng bitboard, hoặc None nếu không có nước đi hợp lệ.
    """
    global tt_cache
    tt_cache.clear()

    if level == 0:
        depth = 1
        temperature = 20
    elif level == 1:
        depth = 2
        temperature = 40
    elif level == 2:
        depth = 4
        temperature = 10
    elif level == 3:
        empty_count = 64 - (white_bits | black_bits).bit_count()
        if empty_count <= 12:
            depth = empty_count
            temperature = 1
        else:
            depth = 6
            temperature = 1
    else:
        raise ValueError(f"Giá trị level={level} không hợp lệ! Hãy truyền từ 0 đến 3.")

    valid_moves = engine.get_valid_moves(color, white_bits, black_bits)

    if not valid_moves:
        return None

    best_score = -np.inf

    alpha = -np.inf
    beta = np.inf

    move_scores = []
    while valid_moves:
        # Lay bit gia tri 1 dau tien cua valid_moves
        move = valid_moves & -valid_moves
        # Xoa di bit gia tri 1 nho nhat
        valid_moves &= valid_moves - 1

        temp_white = white_bits
        temp_black = black_bits
        flips = engine.get_flips(move, color, temp_white, temp_black)

        # Xu ly logic ham
        if color == WHITE_DISK:
            temp_white ^= move | flips
            temp_black ^= flips
        elif color == BLACK_DISK:
            temp_black ^= move | flips
            temp_white ^= flips

        score = minimax(
            engine, temp_white, temp_black, alpha, beta, False, color, depth - 1, level
        )

        if score > best_score:
            best_score = score

        move_scores.append((move, score))

        alpha = max(alpha, best_score)

    return boltzmann_select(move_scores, temperature)
