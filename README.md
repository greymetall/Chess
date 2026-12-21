# Chess

A desktop Chess game implemented in Python using an object-oriented architecture and a custom Make/Unmake move-generation engine

![Chessboard](screenshots/chessboard.png)

## Features

* **Full Chess Rules Engine (`chess_engine.py`):**
  * Complete move validation for all pieces (King, Queen, Rook, Bishop, Knight, Pawn).
  * Special rules support: kingside and queenside castling, *en passant* captures, and pawn promotion.
  * Check, checkmate, and stalemate detection.
  * Fast state-reverting `_make_move` / `_unmake_move` architecture verified by `perft` benchmarks.
* **Interactive Graphical UI (`chessboard.py`):**
  * Visual highlights for the selected piece, legal moves, capture targets, and the last move played.
  * Red cross indicators (`X`) on pseudo-legal squares blocked by check or pins (including castling through attacked squares).
  * Interactive pawn promotion overlay supporting both mouse clicks and hotkeys (`1–4`).
* **AI Opponent *(Planned)*:**
  * Built-in chess bot powered by the Minimax algorithm with Alpha-Beta pruning and positional evaluation tables, allowing single-player matches against the computer.

## Controls

* **Left Click:** Select a piece / execute a highlighted move / choose a promotion piece / restart after checkmate or stalemate.
* **Keys `1`, `2`, `3`, `4`:** Select Queen, Rook, Bishop, or Knight during pawn promotion.
* **Key `R`:** Restart the match at any time.

## Project Structure

* `chess_engine.py` — Core game logic, piece classes, move validation, and `perft` testing.
* `chessboard.py` — `BoardRenderer` class for rendering the board, pieces, highlights, and promotion menu.
* `chess_the_game.py` — `ChessGame` controller class managing the main loop and user input.

## Requirements

* Python 3.9+
* `simple_draw`
* `pygame` (or `pygame-ce`)

## How to Run

```bash
python chess_the_game.py
```