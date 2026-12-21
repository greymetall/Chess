# -*- coding: utf-8 -*-
from __future__ import annotations

SYMBOLS = {
    ('white', 'King'): '♔', ('white', 'Queen'): '♕',
    ('white', 'Rook'): '♖', ('white', 'Bishop'): '♗',
    ('white', 'Knight'): '♘', ('white', 'Pawn'): '♙',
    ('black', 'King'): '♚', ('black', 'Queen'): '♛',
    ('black', 'Rook'): '♜', ('black', 'Bishop'): '♝',
    ('black', 'Knight'): '♞', ('black', 'Pawn'): '♟',
}


class Piece:
    """Base class for all chess pieces"""

    def __init__(self, color: str, x: int, y: int) -> None:
        """Initialize a piece with its color and board coordinates (1..8)"""
        self.color = color
        self.x = x
        self.y = y
        self.has_moved = False

    @property
    def symbol(self) -> str:
        """Return the Unicode chess symbol representing the piece"""
        return SYMBOLS[(self.color, self.__class__.__name__)]

    def raw_moves(self, board: Chessboard) -> list[tuple[int, int]]:
        """Return a list of pseudo-legal destination coordinates (x, y)"""
        return []

    def _slide(self, board: Chessboard, directions: list[tuple[int, int]]) -> list[tuple[int, int]]:
        """Calculate sliding moves along the given direction vectors until blocked"""
        moves = []
        for dx, dy in directions:
            nx, ny = self.x + dx, self.y + dy
            while 1 <= nx <= 8 and 1 <= ny <= 8:
                target = board.get_piece(nx, ny)
                if target is None:
                    moves.append((nx, ny))
                elif target.color != self.color:
                    moves.append((nx, ny))
                    break
                else:
                    break
                nx += dx
                ny += dy
        return moves


class King(Piece):
    """Represents the King: moves one square in any direction or castles two squares"""

    def raw_moves(self, board: Chessboard, include_castling: bool = True) -> list[tuple[int, int]]:
        """Return pseudo-legal King moves, optionally including castling squares"""
        moves = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = self.x + dx, self.y + dy
                if 1 <= nx <= 8 and 1 <= ny <= 8:
                    target = board.get_piece(nx, ny)
                    if target is None or target.color != self.color:
                        moves.append((nx, ny))

        # Check basic castling conditions (unmoved pieces and clear path)
        if include_castling and not self.has_moved:
            y = self.y
            # Kingside castling
            rook_short = board.get_piece(8, y)
            if isinstance(rook_short, Rook) and not rook_short.has_moved:
                if board.get_piece(6, y) is None and board.get_piece(7, y) is None:
                    moves.append((7, y))
            # Queenside castling
            rook_long = board.get_piece(1, y)
            if isinstance(rook_long, Rook) and not rook_long.has_moved:
                if board.get_piece(2, y) is None and board.get_piece(3, y) is None and board.get_piece(4, y) is None:
                    moves.append((3, y))
        return moves


class Queen(Piece):
    """Represents the Queen: moves any number of squares horizontally, vertically, or diagonally"""

    def raw_moves(self, board: Chessboard) -> list[tuple[int, int]]:
        """Return all pseudo-legal Queen moves"""
        return self._slide(board, [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)])


class Rook(Piece):
    """Represents the Rook: moves any number of squares horizontally or vertically"""

    def raw_moves(self, board) -> list[tuple[int, int]]:
        """Return all pseudo-legal Rook moves"""
        return self._slide(board, [(1, 0), (-1, 0), (0, 1), (0, -1)])


class Bishop(Piece):
    """Represents the Bishop: moves any number of squares diagonally"""

    def raw_moves(self, board: Chessboard) -> list[tuple[int, int]]:
        """Return all pseudo-legal Bishop moves"""
        return self._slide(board, [(1, 1), (1, -1), (-1, 1), (-1, -1)])


class Knight(Piece):
    """Represents the Knight: moves in an L-shape (two squares in one direction and one perpendicular)"""

    def raw_moves(self, board: Chessboard) -> list[tuple[int, int]]:
        """Return all pseudo-legal Knight moves"""
        moves = []
        offsets = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
        for dx, dy in offsets:
            nx, ny = self.x + dx, self.y + dy
            if 1 <= nx <= 8 and 1 <= ny <= 8:
                target = board.get_piece(nx, ny)
                if target is None or target.color != self.color:
                    moves.append((nx, ny))
        return moves


class Pawn(Piece):
    """Represents the Pawn: moves forward one or two squares, captures diagonally, and supports en passant"""

    def raw_moves(self, board: Chessboard) -> list[tuple[int, int]]:
        """Return all pseudo-legal Pawn moves"""
        moves = []
        step = 1 if self.color == 'white' else -1
        start_y = 2 if self.color == 'white' else 7

        # Single-square forward step
        if 1 <= self.y + step <= 8 and board.get_piece(self.x, self.y + step) is None:
            moves.append((self.x, self.y + step))
            # Double-square forward step from the starting rank
            if self.y == start_y and board.get_piece(self.x, self.y + 2 * step) is None:
                moves.append((self.x, self.y + 2 * step))

        # Diagonal captures and en passant
        for dx in (-1, 1):
            nx, ny = self.x + dx, self.y + step
            if 1 <= nx <= 8 and 1 <= ny <= 8:
                target = board.get_piece(nx, ny)
                if target is not None and target.color != self.color:
                    moves.append((nx, ny))
                elif board.en_passant_target == (nx, ny):
                    moves.append((nx, ny))
        return moves


class Chessboard:
    """Represents the 8x8 chessboard, game state, and move validation engine"""

    def __init__(self) -> None:
        """Initialize an empty board and set up pieces in their starting positions"""
        self.grid = [[None for _ in range(8)] for _ in range(8)]
        self.turn = 'white'
        self.en_passant_target = None
        self.last_move = None  # Stores ((old_x, old_y), (nx, ny))
        self.setup_pieces()

    def switch_turn(self) -> None:
        """Toggle the active side between 'white' and 'black'"""
        self.turn = 'black' if self.turn == 'white' else 'white'

    def get_piece(self, x: int, y: int) -> Piece | None:
        """Return the piece at board coordinates (x, y), or None if empty or out of bounds"""
        if 1 <= x <= 8 and 1 <= y <= 8:
            return self.grid[8 - y][x - 1]
        return None

    def set_piece(self, x: int, y: int, piece: Piece | None) -> None:
        """Place a piece at board coordinates (x, y) and update its internal coordinates"""
        self.grid[8 - y][x - 1] = piece
        if piece is not None:
            piece.x = x
            piece.y = y

    def setup_pieces(self) -> None:
        """Populate the board with standard initial chess piece positions"""
        back_row = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for _x, _cls in enumerate(back_row, start=1):
            self.set_piece(_x, 1, _cls('white', _x, 1))
            self.set_piece(_x, 8, _cls('black', _x, 8))
        for _x in range(1, 9):
            self.set_piece(_x, 2, Pawn('white', _x, 2))
            self.set_piece(_x, 7, Pawn('black', _x, 7))

    def is_square_attacked(self, x: int, y: int, defender_color: str) -> bool:
        """Return True if square (x, y) is attacked by any opponent piece"""
        attacker_color = 'black' if defender_color == 'white' else 'white'
        for row in self.grid:
            for piece in row:
                if piece and piece.color == attacker_color:
                    if isinstance(piece, King):
                        moves = piece.raw_moves(self, include_castling=False)
                    elif isinstance(piece, Pawn):
                        step = 1 if piece.color == 'white' else -1
                        moves = [(piece.x - 1, piece.y + step), (piece.x + 1, piece.y + step)]
                    else:
                        moves = piece.raw_moves(self)
                    if (x, y) in moves:
                        return True
        return False

    def is_in_check(self, color: str) -> bool:
        """Return True if the King of the specified color is currently in check"""
        for row in self.grid:
            for piece in row:
                if isinstance(piece, King) and piece.color == color:
                    return self.is_square_attacked(piece.x, piece.y, color)
        return False

    def get_legal_moves(self, piece: Piece | None) -> list[tuple[int, int]]:
        """Return a list of strictly legal (x, y) destination coordinates for the given piece"""
        if piece is None or piece.color != self.turn:
            return []
        legal = []
        for nx, ny in piece.raw_moves(self):
            # Additional safety checks for castling
            if isinstance(piece, King) and abs(nx - piece.x) == 2:
                if self.is_in_check(piece.color):
                    continue
                step_x = 1 if nx > piece.x else -1
                if self.is_square_attacked(piece.x + step_x, piece.y, piece.color):
                    continue

            # Make temporary move, verify King safety, then revert
            undo_state = self._make_move(piece, nx, ny)
            if not self.is_in_check(piece.color):
                legal.append((nx, ny))
            self._unmake_move(undo_state)
        return legal

    def get_illegal_moves(self, piece: Piece | None) -> list[tuple[int, int]]:
        """Return a list of pseudo-legal (x, y) moves that are illegal because they leave the King in check"""
        if piece is None or piece.color != self.turn:
            return []
        raw = set(piece.raw_moves(self))
        legal = set(self.get_legal_moves(piece))
        return list(raw - legal)

    def _make_move(self, piece: Piece, nx: int, ny: int, promotion_choice: str = 'Queen') -> tuple:
        """Apply a move on the board and return a state tuple to undo it"""
        old_x, old_y = piece.x, piece.y
        captured_piece = self.get_piece(nx, ny)
        prev_has_moved = piece.has_moved
        prev_ep = self.en_passant_target

        ep_captured = None
        rook_info = None  # (rook, old_rook_x, new_rook_x, prev_rook_has_moved)

        # 1. En passant capture
        if isinstance(piece, Pawn) and (nx, ny) == self.en_passant_target:
            ep_captured = self.get_piece(nx, old_y)
            self.set_piece(nx, old_y, None)

        # 2. Castling (move the corresponding Rook)
        if isinstance(piece, King) and abs(nx - old_x) == 2:
            if nx == 7:
                rook = self.get_piece(8, old_y)
                rook_info = (rook, 8, 6, rook.has_moved)
                self.set_piece(8, old_y, None)
                self.set_piece(6, old_y, rook)
                rook.has_moved = True
            elif nx == 3:
                rook = self.get_piece(1, old_y)
                rook_info = (rook, 1, 4, rook.has_moved)
                self.set_piece(1, old_y, None)
                self.set_piece(4, old_y, rook)
                rook.has_moved = True

        # 3. Update en passant target square
        if isinstance(piece, Pawn) and abs(ny - old_y) == 2:
            self.en_passant_target = (old_x, (old_y + ny) // 2)
        else:
            self.en_passant_target = None

        # 4. Standard piece relocation
        self.set_piece(old_x, old_y, None)
        self.set_piece(nx, ny, piece)
        piece.has_moved = True

        # 5. Pawn promotion
        if isinstance(piece, Pawn) and ny in (1, 8):
            promo_map = {'Queen': Queen, 'Rook': Rook, 'Bishop': Bishop, 'Knight': Knight}
            cls = promo_map.get(promotion_choice, Queen)
            self.set_piece(nx, ny, cls(piece.color, nx, ny))

        return (piece, old_x, old_y, nx, ny, captured_piece, prev_has_moved, prev_ep, ep_captured, rook_info)

    def _unmake_move(self, undo_state: tuple) -> None:
        """Revert a move using the saved state tuple"""
        (piece, old_x, old_y, nx, ny, captured_piece, prev_has_moved, prev_ep, ep_captured, rook_info) = undo_state

        # 1. Restore the moved piece (automatically reverts promoted pawns)
        self.set_piece(old_x, old_y, piece)
        piece.has_moved = prev_has_moved

        # 2. Restore captured piece (or clear destination square)
        self.set_piece(nx, ny, captured_piece)

        # 3. Restore pawn captured via en passant
        if ep_captured is not None:
            self.set_piece(nx, old_y, ep_captured)

        # 4. Restore Rook if castling occurred
        if rook_info is not None:
            rook, old_rx, new_rx, prev_r_moved = rook_info
            self.set_piece(new_rx, old_y, None)
            self.set_piece(old_rx, old_y, rook)
            rook.has_moved = prev_r_moved

        # 5. Restore en passant target square
        self.en_passant_target = prev_ep

    def make_move(self, old_x: int, old_y: int, nx: int, ny: int, promotion_choice: str = 'Queen') -> bool:
        """Validate and execute a move, update last_move, and switch turns"""
        piece = self.get_piece(old_x, old_y)
        if (nx, ny) not in self.get_legal_moves(piece):
            return False
        self._make_move(piece, nx, ny, promotion_choice)
        self.last_move = ((old_x, old_y), (nx, ny))
        self.switch_turn()
        return True

    def get_game_status(self) -> str:
        """Return current game status: 'playing', 'check', 'checkmate', or 'stalemate'"""
        has_moves = False
        for row in self.grid:
            for piece in row:
                if piece and piece.color == self.turn:
                    if self.get_legal_moves(piece):
                        has_moves = True
                        break
            if has_moves:
                break

        if has_moves:
            return 'check' if self.is_in_check(self.turn) else 'playing'
        return 'checkmate' if self.is_in_check(self.turn) else 'stalemate'

    def perft(self, depth: int = 4) -> int:
        """Count all leaf nodes at a given search depth to verify move generation accuracy"""
        if depth == 0:
            return 1

        nodes = 0
        # Collect active pieces upfront since the board grid mutates during recursion
        pieces = [
            p for row in self.grid for p in row
            if p is not None and p.color == self.turn
        ]

        for piece in pieces:
            for nx, ny in self.get_legal_moves(piece):
                # Include all 4 pawn promotion choices as required by standard Perft rules
                promotions = ['Queen', 'Rook', 'Bishop', 'Knight'] if (
                    isinstance(piece, Pawn) and ny in (1, 8)
                ) else [None]

                for promo in promotions:
                    undo_state = self._make_move(piece, nx, ny, promo or 'Queen')
                    self.switch_turn()

                    nodes += self.perft(depth - 1)

                    self.switch_turn()
                    self._unmake_move(undo_state)

        return nodes


if __name__ == '__main__':
    from time import time

    board = Chessboard()
    expected = {1: 20, 2: 400, 3: 8_902, 4: 197_281}

    for depth, target in expected.items():
        t0 = time()
        result = board.perft(depth)
        dt = time() - t0
        status = "OK" if result == target else f"FAIL (expected {target})"
        print(f"Depth {depth}: {result} nodes in {dt:.3f}s -> {status}")