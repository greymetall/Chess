# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import pygame
import simple_draw as sd
from chess_engine import Chessboard


class BoardRenderer:
    """Handles graphical rendering and coordinate conversions for the chessboard UI"""

    SIDE = 70
    START_X = SIDE * 2  # 140
    START_Y = SIDE      # 70

    BACKGROUND_COLOR = sd.COLOR_DARK_ORANGE
    DARK_SQUARE_COLOR = sd.COLOR_DARK_ORANGE
    LIGHT_SQUARE_COLOR = sd.COLOR_WHITE
    SELECTED_SQUARE_COLOR = sd.COLOR_GREEN
    LAST_MOVE_COLOR = sd.COLOR_CYAN  # RGB (245, 246, 130)
    OCCUPIED_SQUARE_BORDER_COLOR = sd.COLOR_RED
    EMPTY_SQUARE_DOT_COLOR = sd.COLOR_YELLOW
    OUTER_BOARD_BORDER_COLOR = sd.COLOR_WHITE
    BOARD_COORDINATE_COLOR = sd.COLOR_WHITE
    LIGHT_PIECE_COLOR = sd.COLOR_WHITE
    DARK_PIECE_COLOR = sd.COLOR_BLACK

    BOARD_LETTERS = 'ABCDEFGH'
    COORDINATE_FONT_SIZE = 20
    PIECE_SYMB_FONT_SIZE = 44
    STATUS_FONT_SIZE = 24

    PROMOTION_CHOICES = ['Queen', 'Rook', 'Bishop', 'Knight']
    PROMOTION_SYMBOLS = {
        'white': {'Queen': '♕', 'Rook': '♖', 'Bishop': '♗', 'Knight': '♘'},
        'black': {'Queen': '♛', 'Rook': '♜', 'Bishop': '♝', 'Knight': '♞'},
    }
    PROMOTION_KEYS_HINT = {'Queen': '1', 'Rook': '2', 'Bishop': '3', 'Knight': '4'}

    def __init__(self, resolution: tuple = (840, 700), title: str = 'Chess The Game') -> None:
        """Configure the display window and initialize the font cache"""
        sd.background_color = self.BACKGROUND_COLOR
        sd.resolution = resolution
        sd.caption = title
        self._font_cache: dict[tuple[int, bool], pygame.font.Font] = {}

    def get_font(self, font_size: int, is_symbol: bool = False) -> pygame.font.Font:
        """Load and cache Segoe UI Symbol (with support ♔♕♖♗♘♙) for chess pieces or Arial for regular text"""
        key = (font_size, is_symbol)
        if key not in self._font_cache:
            if is_symbol:
                win_symbol_font = r'C:\Windows\Fonts\seguisym.ttf'
                if os.path.exists(win_symbol_font):
                    self._font_cache[key] = pygame.font.Font(win_symbol_font, font_size)
                else:
                    self._font_cache[key] = pygame.font.SysFont('Segoe UI Symbol', font_size)
            else:
                self._font_cache[key] = pygame.font.SysFont('Arial', font_size)
        return self._font_cache[key]

    def draw_text(self, left_bottom, text: str,
                  font_size: int = COORDINATE_FONT_SIZE,
                  color: str = OUTER_BOARD_BORDER_COLOR,
                  is_symbol: bool = False) -> None:
        """Render text onto the simple_draw surface using pygame.font"""
        surface = pygame.display.get_surface()
        if surface is None:
            return
        # Using the Segoe UI Symbol / Arial font ensures that chess symbols ♔♕♖♗♘♙ display correctly
        font = self.get_font(font_size, is_symbol=is_symbol)
        text_surf = font.render(str(text), True, color)
        # Convert Y coordinate from bottom-up (simple_draw) to top-down (pygame)
        screen_y = sd.resolution[1] - left_bottom.y - text_surf.get_height()
        surface.blit(text_surf, (left_bottom.x, screen_y))

    def cell_to_pixel(self, x: int, y: int) -> tuple[int, int]:
        """Convert board coordinates (1..8) to bottom-left pixel coordinates (px, py)"""
        px = self.START_X + (x - 1) * self.SIDE
        py = self.START_Y + (y - 1) * self.SIDE
        return px, py

    def pixel_to_cell(self, px: float, py: float) -> tuple[int, int] | None:
        """Convert mouse pixel coordinates (px, py) to board coordinates (1..8), or None if outside"""
        x = int((px - self.START_X) // self.SIDE) + 1
        y = int((py - self.START_Y) // self.SIDE) + 1
        return (x, y) if (1 <= x <= 8 and 1 <= y <= 8) else None

    def draw_board(self, board: Chessboard, selected: tuple[int, int] | None = None,
                   legal_moves: list[tuple[int, int]] | None = None,
                   illegal_moves: list[tuple[int, int]] | None = None,
                   status_text: str = '',
                   footer_text: str = '') -> None:
        """Render the complete board scene: squares, highlights, coordinates, pieces, and status bars"""
        if legal_moves is None:
            legal_moves = []
        if illegal_moves is None:
            illegal_moves = []

        sd.start_drawing()
        sd.clear_screen()

        self._draw_squares(board, selected)
        self._draw_move_hints(board, legal_moves, illegal_moves)
        self._draw_border_and_coordinates()
        self._draw_pieces(board)

        # Top status bar (current turn / check / checkmate)
        if status_text:
            self.draw_text(
                left_bottom=sd.get_point(self.START_X, self.START_Y + self.SIDE * 8 + 15),
                text=status_text,
                font_size=self.STATUS_FONT_SIZE,
                color=self.LIGHT_SQUARE_COLOR
            )

        # Bottom settings bar (game mode, AI level, hotkeys)
        if footer_text:
            self.draw_text(
                left_bottom=sd.get_point(self.START_X, 12),
                text=footer_text,
                font_size=16,
                color=self.BOARD_COORDINATE_COLOR
            )

        sd.finish_drawing()

    def _draw_squares(self, board: Chessboard, selected: tuple[int, int] | None) -> None:
        """Draw the 8x8 grid with highlights for the selected square and last move"""
        last_move_cells = board.last_move if board.last_move is not None else ()
        for y in range(1, 9):
            for x in range(1, 9):
                px, py = self.cell_to_pixel(x, y)
                cell_point = sd.get_point(px, py)

                if selected == (x, y):
                    cell_color = self.SELECTED_SQUARE_COLOR
                elif (x, y) in last_move_cells:
                    cell_color = self.LAST_MOVE_COLOR
                else:
                    cell_color = self.DARK_SQUARE_COLOR if (x + y) % 2 == 0 else self.LIGHT_SQUARE_COLOR

                sd.square(left_bottom=cell_point, side=self.SIDE, color=cell_color, width=0)

    def _draw_move_hints(self, board: Chessboard, legal_moves: list[tuple[int, int]],
                         illegal_moves: list[tuple[int, int]]) -> None:
        """Draw indicators for legal moves (dots/frames) and illegal moves (red crosses)"""
        for mx, my in legal_moves:
            px, py = self.cell_to_pixel(mx, my)
            cell_center = sd.get_point(px + self.SIDE // 2, py + self.SIDE // 2)
            if board.get_piece(mx, my) is not None:
                # Draw a red border frame around capturable opponent pieces
                sd.square(
                    left_bottom=sd.get_point(px + 3, py + 3),
                    side=self.SIDE - 6,
                    color=self.OCCUPIED_SQUARE_BORDER_COLOR,
                    width=4
                )
            else:
                # Draw a yellow dot in the center of empty legal squares
                sd.circle(center_position=cell_center, radius=10, color=self.EMPTY_SQUARE_DOT_COLOR, width=0)
        # Draw red crosses on illegal squares (e.g., pinned moves or check)
        for ix, iy in illegal_moves:
            px, py = self.cell_to_pixel(ix, iy)
            pad = 16  # cell padding
            sd.line(
                start_point=sd.get_point(px + pad, py + pad),
                end_point=sd.get_point(px + self.SIDE - pad, py + self.SIDE - pad),
                color=self.OCCUPIED_SQUARE_BORDER_COLOR,
                width=4
            )
            sd.line(
                start_point=sd.get_point(px + pad, py + self.SIDE - pad),
                end_point=sd.get_point(px + self.SIDE - pad, py + pad),
                color=self.OCCUPIED_SQUARE_BORDER_COLOR,
                width=4
            )

    def _draw_border_and_coordinates(self) -> None:
        """Draw the outer board border and rank/file labels (A-H, 1-8)"""
        sd.square(
            left_bottom=sd.get_point(x=self.START_X, y=self.START_Y),
            side=self.SIDE * 8,
            color=self.OUTER_BOARD_BORDER_COLOR,
            width=4
        )

        # Letters (A–H) and numbers (1–8) along the edges of the board
        for i, letter in enumerate(self.BOARD_LETTERS):
            # Letters at the bottom of the board
            lx = self.START_X + i * self.SIDE + self.SIDE // 2 - 6
            self.draw_text(
                left_bottom=sd.get_point(lx, self.START_Y - 30),
                text=letter,
                font_size=self.COORDINATE_FONT_SIZE,
                color=self.BOARD_COORDINATE_COLOR
            )
            # Rank numbers along the left edge
            ny = self.START_Y + i * self.SIDE + self.SIDE // 2 - 10
            self.draw_text(
                left_bottom=sd.get_point(self.START_X - 30, ny),
                text=str(i + 1),
                font_size=self.COORDINATE_FONT_SIZE,
                color=self.BOARD_COORDINATE_COLOR
            )

    def _draw_pieces(self, board: Chessboard) -> None:
        """Render all active pieces on the board using Unicode symbols"""
        for y in range(1, 9):
            for x in range(1, 9):
                piece = board.get_piece(x, y)
                if piece is not None:
                    px, py = self.cell_to_pixel(x, y)
                    text_pos = sd.get_point(px + 14, py + 12)
                    if piece.color == 'white':
                        # Dark drop-shadow so white pieces remain legible on light squares
                        shadow_pos = sd.get_point(px + 16, py + 10)
                        self.draw_text(
                            left_bottom=shadow_pos,
                            text=piece.symbol,
                            font_size=self.PIECE_SYMB_FONT_SIZE,
                            color=self.DARK_PIECE_COLOR,
                            is_symbol=True
                        )
                        self.draw_text(
                            left_bottom=text_pos,
                            text=piece.symbol,
                            font_size=self.PIECE_SYMB_FONT_SIZE,
                            color=self.LIGHT_PIECE_COLOR,
                            is_symbol=True
                        )
                    else:
                        self.draw_text(
                            left_bottom=text_pos,
                            text=piece.symbol,
                            font_size=self.PIECE_SYMB_FONT_SIZE,
                            color=self.DARK_PIECE_COLOR,
                            is_symbol=True
                        )

    def get_promotion_rects(self) -> dict[str, tuple[int, int, int, int]]:
        """Return pixel bounding boxes (x1, y1, x2, y2) for the 4 promotion choice buttons"""
        box_w = self.SIDE * 4
        start_px = self.START_X + (self.SIDE * 8 - box_w) // 2
        start_py = self.START_Y + (self.SIDE * 8 - self.SIDE) // 2

        rects = {}
        for i, name in enumerate(self.PROMOTION_CHOICES):
            x1 = start_px + i * self.SIDE
            y1 = start_py
            rects[name] = (x1, y1, x1 + self.SIDE, y1 + self.SIDE)
        return rects

    def pixel_to_promotion(self, px: float, py: float) -> str | None:
        """Return the chosen piece name if (px, py) falls inside a promotion button, else None"""
        for name, (x1, y1, x2, y2) in self.get_promotion_rects().items():
            if x1 <= px <= x2 and y1 <= py <= y2:
                return name
        return None

    def draw_promotion_menu(self, color: str) -> None:
        """Render the pawn promotion selection overlay at the center of the board"""
        sd.start_drawing()
        for name, (x1, y1, x2, y2) in self.get_promotion_rects().items():
            # Button background and border
            sd.square(left_bottom=sd.get_point(x1, y1), side=self.SIDE, color=self.SELECTED_SQUARE_COLOR, width=0)
            sd.square(left_bottom=sd.get_point(x1, y1), side=self.SIDE, color=self.OUTER_BOARD_BORDER_COLOR, width=3)

            # Piece symbol
            symbol = self.PROMOTION_SYMBOLS[color][name]
            text_pos = sd.get_point(x1 + 14, y1 + 16)
            if color == 'white':
                self.draw_text(
                    left_bottom=sd.get_point(x1 + 16, y1 + 14),
                    text=symbol,
                    font_size=self.PIECE_SYMB_FONT_SIZE,
                    color=self.DARK_PIECE_COLOR,
                    is_symbol=True
                )
                self.draw_text(
                    left_bottom=text_pos,
                    text=symbol,
                    font_size=self.PIECE_SYMB_FONT_SIZE,
                    color=self.LIGHT_PIECE_COLOR,
                    is_symbol=True
                )
            else:
                self.draw_text(
                    left_bottom=text_pos,
                    text=symbol,
                    font_size=self.PIECE_SYMB_FONT_SIZE,
                    color=self.DARK_PIECE_COLOR,
                    is_symbol=True
                )

            # Hotkey hint (1, 2, 3, 4) at the bottom of the button
            self.draw_text(
                left_bottom=sd.get_point(x1 + 28, y1 + 2),
                text=self.PROMOTION_KEYS_HINT[name],
                font_size=14,
                color=self.DARK_PIECE_COLOR
            )

        sd.finish_drawing()