# -*- coding: utf-8 -*-
import pytest
from chess_engine import Chessboard, King, Queen, Rook, Bishop, Knight, Pawn
from chess_ai import ChessAI


def create_empty_board(turn: str = 'white') -> Chessboard:
    """Helper to create an empty Chessboard without starting pieces."""
    board = Chessboard()
    board.grid = [[None for _ in range(8)] for _ in range(8)]
    board.turn = turn
    board.en_passant_target = None
    board.last_move = None
    return board


class TestBoardSetupAndBasicMoves:
    """Tests for initial piece placement and fundamental movement rules."""

    def test_initial_setup(self) -> None:
        board = Chessboard()
        assert isinstance(board.get_piece(1, 1), Rook)
        assert isinstance(board.get_piece(5, 1), King)
        assert isinstance(board.get_piece(4, 8), Queen)
        assert isinstance(board.get_piece(5, 2), Pawn)
        assert board.get_piece(5, 1).color == 'white'
        assert board.get_piece(5, 8).color == 'black'
        assert board.get_piece(4, 4) is None

    def test_cannot_move_opponent_piece(self) -> None:
        board = Chessboard()
        # White's turn, trying to move a Black pawn
        assert board.make_move(5, 7, 5, 5) is False
        assert board.turn == 'white'

    def test_pawn_single_and_double_step(self) -> None:
        board = Chessboard()
        pawn = board.get_piece(5, 2)
        assert set(board.get_legal_moves(pawn)) == {(5, 3), (5, 4)}

        assert board.make_move(5, 2, 5, 4) is True
        assert board.turn == 'black'
        assert board.en_passant_target == (5, 3)


class TestSpecialRules:
    """Tests for castling, en passant, and pawn promotion."""

    def test_kingside_and_queenside_castling(self) -> None:
        board = create_empty_board('white')
        king = King('white', 5, 1)
        rook_short = Rook('white', 8, 1)
        rook_long = Rook('white', 1, 1)
        board.set_piece(5, 1, king)
        board.set_piece(8, 1, rook_short)
        board.set_piece(1, 1, rook_long)
        board.set_piece(5, 8, King('black', 5, 8))

        legal = board.get_legal_moves(king)
        assert (7, 1) in legal  # Kingside
        assert (3, 1) in legal  # Queenside

        assert board.make_move(5, 1, 7, 1) is True
        assert board.get_piece(7, 1) is king
        assert board.get_piece(6, 1) is rook_short
        assert board.get_piece(8, 1) is None

    def test_castling_blocked_by_attacked_square(self) -> None:
        board = create_empty_board('white')
        king = King('white', 5, 1)
        rook_short = Rook('white', 8, 1)
        board.set_piece(5, 1, king)
        board.set_piece(8, 1, rook_short)
        board.set_piece(5, 8, King('black', 5, 8))
        # Black Rook controls f1 (6, 1), blocking kingside castling
        board.set_piece(6, 8, Rook('black', 6, 8))

        assert (7, 1) not in board.get_legal_moves(king)
        assert (7, 1) in board.get_illegal_moves(king)

    def test_en_passant_capture(self) -> None:
        board = create_empty_board('white')
        board.set_piece(5, 1, King('white', 5, 1))
        board.set_piece(5, 8, King('black', 5, 8))
        white_pawn = Pawn('white', 5, 5)
        black_pawn = Pawn('black', 4, 7)
        board.set_piece(5, 5, white_pawn)
        board.set_piece(4, 7, black_pawn)

        # White makes a waiting King move so Black can advance the pawn two squares
        assert board.make_move(5, 1, 4, 1) is True
        assert board.make_move(4, 7, 4, 5) is True
        assert board.en_passant_target == (4, 6)

        # White captures en passant
        assert (4, 6) in board.get_legal_moves(white_pawn)
        assert board.make_move(5, 5, 4, 6) is True
        assert board.get_piece(4, 6) is white_pawn
        assert board.get_piece(4, 5) is None  # Captured pawn removed

    @pytest.mark.parametrize('promo_choice,expected_cls', [
        ('Queen', Queen),
        ('Rook', Rook),
        ('Bishop', Bishop),
        ('Knight', Knight),
    ])
    def test_pawn_promotion(self, promo_choice, expected_cls) -> None:
        board = create_empty_board('white')
        board.set_piece(5, 1, King('white', 5, 1))
        board.set_piece(8, 8, King('black', 8, 8))
        board.set_piece(1, 7, Pawn('white', 1, 7))

        assert board.make_move(1, 7, 1, 8, promotion_choice=promo_choice) is True
        promoted = board.get_piece(1, 8)
        assert isinstance(promoted, expected_cls)
        assert promoted.color == 'white'


class TestCheckCheckmateAndStalemate:
    """Tests for pins, checkmate, stalemate, and perft integrity."""

    def test_pinned_piece_cannot_expose_king(self) -> None:
        board = create_empty_board('white')
        board.set_piece(5, 1, King('white', 5, 1))
        pinned_rook = Rook('white', 5, 2)
        board.set_piece(5, 2, pinned_rook)
        board.set_piece(5, 8, Rook('black', 5, 8))
        board.set_piece(1, 8, King('black', 1, 8))

        # Moving horizontally exposes the King on file 5
        assert (4, 2) not in board.get_legal_moves(pinned_rook)
        assert (4, 2) in board.get_illegal_moves(pinned_rook)
        # Moving vertically along the pin ray is legal
        assert (5, 3) in board.get_legal_moves(pinned_rook)

    def test_scholars_mate(self) -> None:
        board = Chessboard()
        assert board.make_move(5, 2, 5, 4)  # 1. e4
        assert board.make_move(5, 7, 5, 5)  # 1... e5
        assert board.make_move(6, 1, 3, 4)  # 2. Bc4
        assert board.make_move(2, 8, 3, 6)  # 2... Nc6
        assert board.make_move(4, 1, 8, 5)  # 3. Qh5
        assert board.make_move(7, 8, 6, 6)  # 3... Nf6??
        assert board.make_move(8, 5, 6, 7)  # 4. Qxf7#

        assert board.get_game_status() == 'checkmate'

    def test_stalemate(self) -> None:
        board = create_empty_board('black')
        board.set_piece(8, 8, King('black', 8, 8))
        board.set_piece(6, 7, Queen('white', 6, 7))
        board.set_piece(7, 6, King('white', 7, 6))

        assert board.get_game_status() == 'stalemate'

    def test_perft_depth_3(self) -> None:
        board = Chessboard()
        assert board.perft(1) == 20
        assert board.perft(2) == 400
        assert board.perft(3) == 8902


class TestChessAI:
    """Tests for AI move selection and tactical awareness."""

    def test_ai_captures_undefended_queen(self) -> None:
        board = create_empty_board('black')
        board.set_piece(5, 8, King('black', 5, 8))
        board.set_piece(5, 1, King('white', 5, 1))
        board.set_piece(4, 7, Rook('black', 4, 7))
        board.set_piece(4, 3, Queen('white', 4, 3))

        ai = ChessAI(color='black', depth=2)
        move = ai.choose_move(board)
        assert move == (4, 7, 4, 3, 'Queen')

    def test_ai_finds_mate_in_one(self) -> None:
        board = create_empty_board('black')
        board.set_piece(8, 1, King('white', 8, 1))
        board.set_piece(7, 2, Pawn('white', 7, 2))
        board.set_piece(8, 2, Pawn('white', 8, 2))
        board.set_piece(5, 8, King('black', 5, 8))
        board.set_piece(1, 4, Rook('black', 1, 4))

        ai = ChessAI(color='black', depth=2)
        move = ai.choose_move(board)
        # Back-rank mate: Ra1#
        assert move == (1, 4, 1, 1, 'Queen')