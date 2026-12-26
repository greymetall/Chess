# -*- coding: utf-8 -*-
from __future__ import annotations
import random
from chess_engine import Chessboard, Pawn, Knight, Bishop, Rook, Queen, King


class ChessAI:
    """Chess AI opponent using Minimax with Alpha-Beta pruning and Piece-Square Tables"""

    PIECE_VALUES = {
        Pawn: 100,
        Knight: 320,
        Bishop: 330,
        Rook: 500,
        Queen: 900,
        King: 20000,
    }

    # Positional bonuses from White's perspective (row 0 = rank 8, row 7 = rank 1)
    PAWN_PST = [
        [ 0,  0,  0,  0,  0,  0,  0,  0],
        [50, 50, 50, 50, 50, 50, 50, 50],
        [10, 10, 20, 30, 30, 20, 10, 10],
        [ 5,  5, 10, 25, 25, 10,  5,  5],
        [ 0,  0,  0, 20, 20,  0,  0,  0],
        [ 5, -5,-10,  0,  0,-10, -5,  5],
        [ 5, 10, 10,-20,-20, 10, 10,  5],
        [ 0,  0,  0,  0,  0,  0,  0,  0],
    ]

    KNIGHT_PST = [
        [-50,-40,-30,-30,-30,-30,-40,-50],
        [-40,-20,  0,  0,  0,  0,-20,-40],
        [-30,  0, 10, 15, 15, 10,  0,-30],
        [-30,  5, 15, 20, 20, 15,  5,-30],
        [-30,  0, 15, 20, 20, 15,  0,-30],
        [-30,  5, 10, 15, 15, 10,  5,-30],
        [-40,-20,  0,  5,  5,  0,-20,-40],
        [-50,-40,-30,-30,-30,-30,-40,-50],
    ]

    BISHOP_PST = [
        [-20,-10,-10,-10,-10,-10,-10,-20],
        [-10,  0,  0,  0,  0,  0,  0,-10],
        [-10,  0,  5, 10, 10,  5,  0,-10],
        [-10,  5,  5, 10, 10,  5,  5,-10],
        [-10,  0, 10, 10, 10, 10,  0,-10],
        [-10, 10, 10, 10, 10, 10, 10,-10],
        [-10,  5,  0,  0,  0,  0,  5,-10],
        [-20,-10,-10,-10,-10,-10,-10,-20],
    ]

    ROOK_PST = [
        [  0,  0,  0,  0,  0,  0,  0,  0],
        [  5, 10, 10, 10, 10, 10, 10,  5],
        [ -5,  0,  0,  0,  0,  0,  0, -5],
        [ -5,  0,  0,  0,  0,  0,  0, -5],
        [ -5,  0,  0,  0,  0,  0,  0, -5],
        [ -5,  0,  0,  0,  0,  0,  0, -5],
        [ -5,  0,  0,  0,  0,  0,  0, -5],
        [  0,  0,  0,  5,  5,  0,  0,  0],
    ]

    QUEEN_PST = [
        [-20,-10,-10, -5, -5,-10,-10,-20],
        [-10,  0,  0,  0,  0,  0,  0,-10],
        [-10,  0,  5,  5,  5,  5,  0,-10],
        [ -5,  0,  5,  5,  5,  5,  0, -5],
        [  0,  0,  5,  5,  5,  5,  0, -5],
        [-10,  5,  5,  5,  5,  5,  0,-10],
        [-10,  0,  5,  0,  0,  0,  0,-10],
        [-20,-10,-10, -5, -5,-10,-10,-20],
    ]

    KING_PST = [
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-20,-30,-30,-40,-40,-30,-30,-20],
        [-10,-20,-20,-20,-20,-20,-20,-10],
        [ 20, 20,  0,  0,  0,  0, 20, 20],
        [ 20, 30, 10,  0,  0, 10, 30, 20],
    ]

    PST_MAP = {
        Pawn: PAWN_PST,
        Knight: KNIGHT_PST,
        Bishop: BISHOP_PST,
        Rook: ROOK_PST,
        Queen: QUEEN_PST,
        King: KING_PST,
    }

    CHECKMATE_SCORE = 100000

    def __init__(self, color: str = 'black', depth: int = 3) -> None:
        """Initialize the AI player with its assigned color and search depth"""
        self.color = color
        self.depth = depth

    def evaluate_board(self, board: Chessboard) -> int:
        """Evaluate the board statically from White's perspective (positive = White advantage)"""
        score = 0
        for row_idx, row in enumerate(board.grid):
            for col_idx, piece in enumerate(row):
                if piece is None:
                    continue

                base_val = self.PIECE_VALUES[type(piece)]
                pst = self.PST_MAP[type(piece)]

                if piece.color == 'white':
                    pos_val = pst[row_idx][col_idx]
                    score += base_val + pos_val
                else:
                    # Mirror vertically for Black pieces
                    pos_val = pst[7 - row_idx][col_idx]
                    score -= base_val + pos_val

        return score

    def _get_ordered_moves(self, board: Chessboard) -> list[tuple[int, int, int, int, str]]:
        """Generate all legal moves for the active side, prioritizing captures and promotions"""
        scored_moves = []
        pieces = [p for row in board.grid for p in row if p is not None and p.color == board.turn]

        for piece in pieces:
            old_x, old_y = piece.x, piece.y
            for nx, ny in board.get_legal_moves(piece):
                priority = 0
                target = board.get_piece(nx, ny)
                if target is not None:
                    # MVV-LVA heuristic: capturing high-value pieces with low-value pieces first
                    priority += 10 * self.PIECE_VALUES[type(target)] - self.PIECE_VALUES[type(piece)]

                if isinstance(piece, Pawn) and ny in (1, 8):
                    priority += 800
                    scored_moves.append((priority, old_x, old_y, nx, ny, 'Queen'))
                else:
                    scored_moves.append((priority, old_x, old_y, nx, ny, 'Queen'))

        # Shuffle equal-priority moves slightly so the AI varies its openings
        random.shuffle(scored_moves)
        scored_moves.sort(key=lambda item: item[0], reverse=True)
        return [(ox, oy, nx, ny, promo) for _, ox, oy, nx, ny, promo in scored_moves]

    def _minimax(self, board: Chessboard, depth: int, alpha: float, beta: float, maximizing: bool) -> int:
        """Recursive Minimax search with Alpha-Beta pruning"""
        if depth == 0:
            return self.evaluate_board(board)

        moves = self._get_ordered_moves(board)
        if not moves:
            if board.is_in_check(board.turn):
                # Prefer faster checkmates by adding/subtracting remaining depth
                return (-self.CHECKMATE_SCORE - depth) if maximizing else (self.CHECKMATE_SCORE + depth)
            return 0  # Stalemate

        if maximizing:
            max_eval = -float('inf')
            for ox, oy, nx, ny, promo in moves:
                piece = board.get_piece(ox, oy)
                undo_state = board._make_move(piece, nx, ny, promo)
                board.switch_turn()

                eval_score = self._minimax(board, depth - 1, alpha, beta, False)

                board.switch_turn()
                board._unmake_move(undo_state)

                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return int(max_eval)
        else:
            min_eval = float('inf')
            for ox, oy, nx, ny, promo in moves:
                piece = board.get_piece(ox, oy)
                undo_state = board._make_move(piece, nx, ny, promo)
                board.switch_turn()

                eval_score = self._minimax(board, depth - 1, alpha, beta, True)

                board.switch_turn()
                board._unmake_move(undo_state)

                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return int(min_eval)

    def choose_move(self, board: Chessboard) -> tuple[int, int, int, int, str] | None:
        """Select and return the best move (old_x, old_y, nx, ny, promo) for the AI's color"""
        moves = self._get_ordered_moves(board)
        if not moves:
            return None

        maximizing = (self.color == 'white')
        best_move = moves[0]
        best_score = -float('inf') if maximizing else float('inf')
        alpha = -float('inf')
        beta = float('inf')

        for ox, oy, nx, ny, promo in moves:
            piece = board.get_piece(ox, oy)
            undo_state = board._make_move(piece, nx, ny, promo)
            board.switch_turn()

            score = self._minimax(board, self.depth - 1, alpha, beta, not maximizing)

            board.switch_turn()
            board._unmake_move(undo_state)

            if maximizing:
                if score > best_score:
                    best_score = score
                    best_move = (ox, oy, nx, ny, promo)
                alpha = max(alpha, best_score)
            else:
                if score < best_score:
                    best_score = score
                    best_move = (ox, oy, nx, ny, promo)
                beta = min(beta, best_score)

        return best_move