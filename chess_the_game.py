# -*- coding: utf-8 -*-
from __future__ import annotations
import pygame
import simple_draw as sd
import chess_engine as engine
from chessboard import BoardRenderer
from chess_ai import ChessAI


class ChessGame:
    """Main game controller managing the event loop, user input, and game state"""

    KEY_PROMO_MAP = {
        pygame.K_1: 'Queen', pygame.K_KP1: 'Queen',
        pygame.K_2: 'Rook', pygame.K_KP2: 'Rook',
        pygame.K_3: 'Bishop', pygame.K_KP3: 'Bishop',
        pygame.K_4: 'Knight', pygame.K_KP4: 'Knight',
    }

    DIFFICULTY_LEVELS = [
        ('Лёгкий', 1),
        ('Средний', 2),
        ('Сложный', 3),
        ('Очень сложный', 4)
    ]

    def __init__(self) -> None:
        """Initialize the board engine, UI renderer, optional AI, and input tracking state"""
        self.renderer = BoardRenderer()
        self.vs_ai: bool = True
        self.human_color: str = 'white'
        self.difficulty_idx: int = 1  # Default: 'Средний' (depth=2)
        self.ai: ChessAI | None = None

        self.board: engine.Chessboard | None = None
        self.selected_cell: tuple[int, int] | None = None
        self.legal_moves: list[tuple[int, int]] = []
        self.illegal_moves: list[tuple[int, int]] = []
        self.game_over: bool = False
        self.pending_promotion: tuple[int, int, int, int] | None = None  # Stores (old_x, old_y, nx, ny) during pawn promotion

        self.was_pressed: bool = False
        self._prev_keys: dict[int, bool] = {}
        self.reset_game()  # Initial rendering of the start position on launch

    def _is_key_just_pressed(self, key_code: int) -> bool:
        """Return True only on the initial frame a physical key is pressed"""
        is_down = bool(pygame.key.get_pressed()[key_code])
        was_down = self._prev_keys.get(key_code, False)
        self._prev_keys[key_code] = is_down
        return is_down and not was_down

    def get_promotion_key(self) -> str | None:
        """Return the selected promotion piece name if keys 1-4 are pressed (including NumPad keys), else None"""
        pressed = pygame.key.get_pressed()
        for key_code, piece_name in self.KEY_PROMO_MAP.items():
            if pressed[key_code]:
                return piece_name
        return None

    def get_status_message(self, is_promoting: bool = False, ai_thinking: bool = False) -> str:
        """Build a localized status message for the top bar of the game window"""
        if is_promoting:
            return 'Выберите фигуру: кликните или нажмите 1 / 2 / 3 / 4'
        if ai_thinking:
            return 'Компьютер думает...'

        status = self.board.get_game_status()
        turn_ru = 'Белых' if self.board.turn == 'white' else 'Чёрных'

        if status == 'check':
            return f'Ход {turn_ru} — ШАХ!'
        elif status == 'checkmate':
            winner = 'Чёрные' if self.board.turn == 'white' else 'Белые'
            return f'МАТ! Победили {winner}. Нажмите R для новой игры'
        elif status == 'stalemate':
            return 'ПАТ! Ничья. Нажмите R для новой игры'
        return f'Ход {turn_ru}'

    def get_footer_message(self) -> str:
        """Build a summary string showing current mode, AI difficulty, and control hotkeys"""
        if not self.vs_ai:
            return 'Режим: 2 игрока (PvP)  |  [M] Сменить режим  |  [R] Рестарт'

        diff_name = self.DIFFICULTY_LEVELS[self.difficulty_idx][0]
        side_ru = 'Белые' if self.human_color == 'white' else 'Чёрные'
        return f'Режим: 1 игрок ({side_ru}) | ИИ: {diff_name} | [M] Режим [L] Сложность [C] Цвет [R] Рестарт'

    def _sync_ai_instance(self) -> None:
        """Create or update the ChessAI instance based on current mode and difficulty settings"""
        if not self.vs_ai:
            self.ai = None
            return
        depth = self.DIFFICULTY_LEVELS[self.difficulty_idx][1]
        ai_color = 'black' if self.human_color == 'white' else 'white'
        self.ai = ChessAI(color=ai_color, depth=depth)

    def reset_game(self) -> None:
        """Reset the chessboard to its initial state and redraw the screen"""
        self.board = engine.Chessboard()
        self.selected_cell = None
        self.legal_moves = []
        self.illegal_moves = []
        self.game_over = False
        self.pending_promotion = None  # Stores (old_x, old_y, nx, ny) during piece selection
        self._sync_ai_instance()
        self.refresh_screen()

    def refresh_screen(self, is_promoting: bool = False, ai_thinking: bool = False) -> None:
        """Redraw the board along with the current selection, hints, and status text"""
        self.renderer.draw_board(
            self.board,
            self.selected_cell,
            self.legal_moves,
            self.illegal_moves,
            self.get_status_message(is_promoting=is_promoting, ai_thinking=ai_thinking),
            self.get_footer_message()
        )

    def finish_move(self, old_x: int, old_y: int, nx: int, ny: int, promo: str = 'Queen') -> None:
        """Execute a validated move, update game-over status, and redraw the board"""
        self.board.make_move(old_x, old_y, nx, ny, promotion_choice=promo)
        self.selected_cell = None
        self.legal_moves = []
        self.illegal_moves = []
        self.game_over = self.board.get_game_status() in ('checkmate', 'stalemate')
        self.refresh_screen()

    def handle_hotkeys(self) -> bool:
        """Process global control hotkeys (R, M, L, C). Return True if a state reset occurred"""
        if self._is_key_just_pressed(pygame.K_r):
            self.reset_game()
            return True

        if self._is_key_just_pressed(pygame.K_m):
            self.vs_ai = not self.vs_ai
            self.reset_game()
            return True

        if self.vs_ai and self._is_key_just_pressed(pygame.K_l):
            self.difficulty_idx = (self.difficulty_idx + 1) % len(self.DIFFICULTY_LEVELS)
            self._sync_ai_instance()
            self.refresh_screen()
            return False

        if self.vs_ai and self._is_key_just_pressed(pygame.K_c):
            self.human_color = 'black' if self.human_color == 'white' else 'white'
            self.reset_game()
            return True

        return False

    def handle_promotion_input(self, just_clicked: bool, mouse_pos) -> None:
        """Handle piece selection via keyboard (1-4) or mouse click during pawn promotion"""
        # 1. Check hotkeys 1-4 (including NumPad keys)
        chosen_promo = self.get_promotion_key()
        # 2. Check mouse click on the promotion overlay
        if chosen_promo is None and just_clicked:
            chosen_promo = self.renderer.pixel_to_promotion(mouse_pos.x, mouse_pos.y)

        if chosen_promo is not None:
            old_x, old_y, nx, ny = self.pending_promotion
            self.pending_promotion = None
            self.finish_move(old_x, old_y, nx, ny, promo=chosen_promo)

    def handle_board_click(self, mouse_pos) -> None:
        """Handle a left mouse click on the board for piece selection or move execution"""
        # Left mouse click handling (in-game)
        clicked_cell = self.renderer.pixel_to_cell(mouse_pos.x, mouse_pos.y)
        if clicked_cell is None:
            return

        cx, cy = clicked_cell

        # Case 1: Execute a move to a highlighted legal destination square
        if self.selected_cell is not None and (cx, cy) in self.legal_moves:
            old_x, old_y = self.selected_cell
            moving_piece = self.board.get_piece(old_x, old_y)

            # Trigger promotion menu if a Pawn reaches the final rank
            if isinstance(moving_piece, engine.Pawn) and cy in (1, 8):
                self.pending_promotion = (old_x, old_y, cx, cy)
                self.refresh_screen(is_promoting=True)
                self.renderer.draw_promotion_menu(self.board.turn)
                return

            self.finish_move(old_x, old_y, cx, cy)
            return

        # Case 2: Select, deselect, or switch between friendly pieces
        clicked_piece = self.board.get_piece(cx, cy)
        if clicked_piece is not None and clicked_piece.color == self.board.turn:
            # Deselect if the same piece was clicked
            if self.selected_cell == (cx, cy):
                self.selected_cell, self.legal_moves, self.illegal_moves = None, [], []
            else:
                self.selected_cell = (cx, cy)
                self.legal_moves = self.board.get_legal_moves(clicked_piece)
                self.illegal_moves = self.board.get_illegal_moves(clicked_piece)
        else:
            # Clicking an empty square or an opponent's piece clears the selection
            self.selected_cell, self.legal_moves, self.illegal_moves = None, [], []

        # Re-render the board after processing the click
        self.refresh_screen()

    def _should_ai_move(self) -> bool:
        """Return True if it is currently the AI's turn to make a move"""
        return (not self.game_over and self.pending_promotion is None and
                self.ai is not None and self.board.turn == self.ai.color)

    def run(self) -> None:
        """Start the main 60 FPS game loop"""
        while not sd.user_want_exit():
            # Get mouse and keyboard state from simple_draw
            mouse_pos, mouse_buttons = sd.get_mouse_state()
            is_pressed = bool(mouse_buttons[0])  # Left mouse button
            just_clicked = is_pressed and not self.was_pressed

            # --- PIECE SELECTION MODE FOR PAWN PROMOTION ---
            # Global hotkeys work when not inside the pawn promotion overlay
            if self.pending_promotion is None and self.handle_hotkeys():
                self.was_pressed = is_pressed
                continue

            # AI Turn
            if self._should_ai_move():
                self.refresh_screen(ai_thinking=True)
                ai_move = self.ai.choose_move(self.board)
                if ai_move is not None:
                    ox, oy, nx, ny, promo = ai_move
                    self.finish_move(ox, oy, nx, ny, promo=promo)
            elif self.pending_promotion is not None:
                self.handle_promotion_input(just_clicked, mouse_pos)
            elif just_clicked and not self.game_over:
                # Handle left mouse click (in-game)
                self.handle_board_click(mouse_pos)

            self.was_pressed = is_pressed
            # Cap loop rate at ~60 FPS to prevent excessive CPU usage
            sd.sleep(0.016)


if __name__ == '__main__':
    game = ChessGame()
    game.run()