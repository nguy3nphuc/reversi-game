"""
engine.py – Lớp xử lý trạng thái và luật đi của Othello bằng bitboard.
"""
import numpy as np
from constants import BLACK_DISK, WHITE_DISK


class Engine:
    """Lớp Engine quản lý bàn cờ, nước đi hợp lệ và thao tác lật quân."""

    def __init__(self):
        self.white = 0
        self.black = 0
        self.__setup_board()

    def __setup_board(self):
        """Khởi tạo trạng thái ban đầu của bàn cờ Othello.

        Thiết lập hai quân trắng và hai quân đen ở vị trí giữa bàn theo luật
        chuẩn của Othello.
        """
        self.white = (1 << 27) | (1 << 36)
        self.black = (1 << 28) | (1 << 35)

    def get_board(self):
        """Chuyển trạng thái bitboard thành ma trận 8x8 tiện lợi cho hiển thị."""
        board = np.zeros((8, 8), dtype=int)
        for r in range(8):
            for c in range(8):
                index = r * 8 + c
                bit = 1 << index
                if self.white & bit:
                    board[r][c] = WHITE_DISK
                elif self.black & bit:
                    board[r][c] = BLACK_DISK
        return board

    def get_disk(self, row, col):
        """Lấy giá trị quân cờ tại ô (row, col).

        Trả về WHITE_DISK, BLACK_DISK hoặc None nếu ô rỗng.
        """
        indx = row * 8 + col
        if (self.white >> indx) & 1:
            return WHITE_DISK
        elif (self.black >> indx) & 1:
            return BLACK_DISK
        else:
            return None

    @staticmethod
    def shift_left(x):
        """Dịch bitboard sang trái một ô, tránh tràn biên cột A."""
        return (x >> 1) & 0x7F7F7F7F7F7F7F7F

    @staticmethod
    def shift_right(x):
        """Dịch bitboard sang phải một ô, tránh tràn biên cột H."""
        return (x << 1) & 0xFEFEFEFEFEFEFEFE

    @staticmethod
    def shift_up(x):
        """Dịch bitboard lên trên một hàng."""
        return x >> 8

    @staticmethod
    def shift_down(x):
        """Dịch bitboard xuống một hàng."""
        return (x << 8) & 0xFFFFFFFFFFFFFFFF

    @staticmethod
    def shift_ul(x):
        """Dịch bitboard chéo trên-trái, tránh tràn cột A."""
        return (x >> 9) & 0x7F7F7F7F7F7F7F7F

    @staticmethod
    def shift_ur(x):
        """Dịch bitboard chéo trên-phải, tránh tràn cột H."""
        return (x >> 7) & 0xFEFEFEFEFEFEFEFE

    @staticmethod
    def shift_dl(x):
        """Dịch bitboard chéo dưới-trái, tránh tràn cột A."""
        return (x << 7) & 0x7F7F7F7F7F7F7F7F

    @staticmethod
    def shift_dr(x):
        """Dịch bitboard chéo dưới-phải, tránh tràn cột H."""
        return (x << 9) & 0xFEFEFEFEFEFEFEFE

    def _get_flips_in_direction(
        self, move, color, shift_func, white_bits=None, black_bits=None
    ):
        """Tính các quân cần lật theo một hướng xác định.

        move: bitboard của nước đi hiện tại.
        color: màu quân hiện tại (WHITE_DISK hoặc BLACK_DISK).
        shift_func: hàm dịch bit theo hướng muốn kiểm tra.
        """
        flips = 0

        ally, opponent = (
            (white_bits, black_bits)
            if color == WHITE_DISK
            else (black_bits, white_bits)
        )
        x = shift_func(move)

        while x & opponent:
            flips |= x
            x = shift_func(x)

        if x & ally:
            return flips
        else:
            return 0

    def get_valid_moves(self, color, white_bits=None, black_bits=None):
        """Tính tất cả nước đi hợp lệ cho một màu cờ trong trạng thái hiện tại.

        Trả về bitboard chứa các vị trí nước đi hợp lệ.
        """
        DIRECTIONS = (
            self.shift_up,
            self.shift_down,
            self.shift_left,
            self.shift_right,
            self.shift_ul,
            self.shift_ur,
            self.shift_dl,
            self.shift_dr,
        )

        w = self.white if white_bits is None else white_bits
        b = self.black if black_bits is None else black_bits

        ally, opponent = (w, b) if color == WHITE_DISK else (b, w)
        valid_moves = 0

        empty = ~(ally | opponent) & 0xFFFFFFFFFFFFFFFF
        # while empty:
        #     current_flips = 0
        #     index = (empty & -empty).bit_length() - 1
        #     move = 1 << index
        #     for shift_func in DIRECTIONS:
        #         current_flips |= self._get_flips_in_direction(move, color, shift_func)
        #     if current_flips:
        #         valid_moves |= move
        #     empty &= empty - 1
        # return valid_moves
        for shift_func in DIRECTIONS:
            # Tim quan dich theo mot huong
            candidates = shift_func(ally) & opponent
            while candidates:
                # Dich bit de tim neu co quan dich theo huong do
                # Neu vi tri nam sau theo huong nhat dinh cua candidate hien tai la empty thi day chinh la nuoc di hop ly -> cap nhat
                valid_moves |= shift_func(candidates) & empty
                # Cap nhat candidates
                candidates = shift_func(candidates) & opponent
        return valid_moves

    def get_flips(self, move, color, white_bits=None, black_bits=None):
        """Tính bitboard các quân đối phương bị lật khi đi `move`.

        Tổng hợp kết quả từ tất cả hướng có thể.
        """
        DIRECTIONS = (
            self.shift_up,
            self.shift_down,
            self.shift_left,
            self.shift_right,
            self.shift_ul,
            self.shift_ur,
            self.shift_dl,
            self.shift_dr,
        )
        w = self.white if white_bits is None else white_bits
        b = self.black if black_bits is None else black_bits
        flips = 0
        for shift_func in DIRECTIONS:
            flips |= self._get_flips_in_direction(move, color, shift_func, w, b)
        return flips

    def make_move(self, move, color):
        """Thực hiện nước đi `move` và cập nhật trạng thái bitboard.

        Trả về True nếu nước đi hợp lệ và đã được áp dụng, False nếu không hợp lệ.
        """
        if move & (self.white | self.black):
            return False
        flips = self.get_flips(move, color)
        if not flips:
            print("This is not a valid move")
            return False
        else:
            if color == WHITE_DISK:
                self.white ^= move | flips
                self.black ^= flips
            elif color == BLACK_DISK:
                self.black ^= move | flips
                self.white ^= flips
            return True
