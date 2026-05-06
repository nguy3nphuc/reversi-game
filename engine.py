import numpy as np
from constants import BLACK_DISK, WHITE_DISK


class Engine:
    def __init__(self):
        self.white = 0
        self.black = 0
        self.__setup_board()

    def __setup_board(self):
        """Setup the game"""
        self.white = (1 << 27) | (1 << 36)
        self.black = (1 << 28) | (1 << 35)

    def get_board(self):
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
        indx = row * 8 + col
        if (self.white >> indx) & 1:
            return WHITE_DISK
        elif (self.black >> indx) & 1:
            return BLACK_DISK
        else:
            return None

    @staticmethod
    def shift_left(x):
        return (x >> 1) & 0x7F7F7F7F7F7F7F7F

    @staticmethod
    def shift_right(x):
        return (x << 1) & 0xFEFEFEFEFEFEFEFE

    @staticmethod
    def shift_up(x):
        return x >> 8

    @staticmethod
    def shift_down(x):
        return (x << 8) & 0xFFFFFFFFFFFFFFFF

    @staticmethod
    def shift_ul(x):
        return (x >> 9) & 0x7F7F7F7F7F7F7F7F

    @staticmethod
    def shift_ur(x):
        return (x >> 7) & 0xFEFEFEFEFEFEFEFE

    @staticmethod
    def shift_dl(x):
        return (x << 7) & 0x7F7F7F7F7F7F7F7F

    @staticmethod
    def shift_dr(x):
        return (x << 9) & 0xFEFEFEFEFEFEFEFE

    def _get_flips_in_direction(
        self, move, color, shift_func, white_bits=None, black_bits=None
    ):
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
