# Chess
[![Run Chess Tests](https://github.com/greymetall/Chess/actions/workflows/tests.yml/badge.svg)](https://github.com/greymetall/Chess/actions/workflows/tests.yml)

A desktop Chess game implemented in Python using an object-oriented architecture, a custom Make/Unmake move-generation engine, and an AI opponent powered by Minimax with Alpha-Beta pruning.

![Start_the_game](screenshots/chessboard.png)
![Checkmate](screenshots/checkmate.png)

## Features

* **Full Chess Rules Engine (`chess_engine.py`):**
  * Complete move validation for all pieces (King, Queen, Rook, Bishop, Knight, Pawn).
  * Special rules support: kingside and queenside castling, *en passant* captures, and pawn promotion.
  * Check, checkmate, and stalemate detection.
  * Fast state-reverting `_make_move` / `_unmake_move` architecture verified by `perft` benchmarks.
* **AI Opponent (`chess_ai.py`):**
  * Built-in chess bot powered by the Minimax search engine with Alpha-Beta pruning, MVV-LVA move ordering, and positional Piece-Square Tables (PST).
  * Supports single-player matches against the computer (as White or Black) as well as local two-player mode (PvP).
  * Four adjustable difficulty levels (`Easy`, `Medium`, `Hard`, `Very Hard`) based on search depth.
* **Interactive Graphical UI (`chessboard.py`):**
  * Visual highlights for the selected piece, legal moves, capture targets, and the last move played.
  * Red cross indicators (`X`) on pseudo-legal squares blocked by check or pins (including castling through attacked squares).
  * Interactive pawn promotion overlay supporting both mouse clicks and hotkeys (`1–4`).
  * Live status bar and bottom control panel displaying active game mode, player color, and AI difficulty.

## Controls

* **Left Click:** Select a piece / execute a highlighted move / choose a promotion piece.
* **Keys `1`, `2`, `3`, `4`:** Select Queen, Rook, Bishop, or Knight during pawn promotion.
* **Key `M`:** Toggle game mode (**1 Player vs AI** / **2 Players PvP**).
* **Key `L`:** Cycle AI difficulty level (**Easy** / **Medium** / **Hard** / **Very Hard**).
* **Key `C`:** Switch player color (**White** / **Black**) in single-player mode.
* **Key `R`:** Restart the match at any time (including after checkmate or stalemate).

## Project Structure

* `chess_engine.py` — Core game logic, piece classes, move validation, and `perft` testing.
* `chess_ai.py` — `ChessAI` class implementing Minimax, Alpha-Beta pruning, move ordering, and board evaluation.
* `chessboard.py` — `BoardRenderer` class for rendering the board, pieces, highlights, and promotion menu.
* `chess_the_game.py` — `ChessGame` controller class managing the main loop and user input.

## Requirements

* Python 3.10+
* `simple_draw`
* `pygame` (or `pygame-ce`)

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the game:
   ```bash
   python chess_the_game.py
   ```