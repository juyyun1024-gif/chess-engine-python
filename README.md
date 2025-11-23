# Python Chess Engine

A fully custom chess engine implemented in Python.  
Supports complete move generation, full chess rules, legal move filtering, evaluation, and multiple AI opponents.

The goal is to build a correct, readable, and test-driven chess engine from scratch.

---

## Features

### Engine Core
- Full move generation for all pieces  
- Legal move filtering (king safety enforced)  
- Check, checkmate, stalemate detection  
- FEN parsing and serialization  
- Stateful move application:
  - Castling (with all rule checks)  
  - En passant  
  - Pawn promotion  
  - Halfmove & fullmove counters  

### AI Controllers
- **Random AI** — picks a random legal move  
- **Greedy AI** — one-ply material evaluation  
  - White maximizes score  
  - Black minimizes score  

### CLI Game Mode

`play_cli_modes.py` lets you play:

- Human vs Human  
- Human vs AI  
- AI vs AI  

Choose controller per side:

- Human  
- Random AI  
- Greedy AI  

---

## Project Structure

```
chess-engine-python/
├── chess_project.py       # Core engine (movegen, rules, AIs)
├── play_cli_modes.py      # CLI interface for running games
├── tests/                 # Unittest suite
└── README.md
```

---

## Usage

### Run the game:
```bash
python play_cli_modes.py
```

You will be asked to select a controller for White and Black.  
The board prints after every move, and the game ends on:

- checkmate  
- stalemate  
- resignation  

(Additional draw rules coming soon.)

---

## Testing

The unittest suite covers:

- Piece move generation  
- Sliding & blocker logic  
- Checks, pins, discovered checks  
- Legal move filtering  
- Castling / en passant correctness  
- FEN parsing & reconstruction  
- AI move validity  

Run all tests:

```bash
python -m unittest
```

---

## Roadmap

### Rules / Engine
- Threefold repetition detection  
- 50-move rule support  
- Insufficient material detection  
- Improved evaluation (mobility, piece-square tables)

### AI
- Minimax search  
- Alpha-beta pruning  
- Quiescence search  
- Opening book  

### Interface
- PyGame or Tkinter GUI  
- Web version (JavaScript port)

---

## Motivation

This project was built to understand:

- how chess engines implement rules  
- how legal move generation works  
- how to track full board state correctly  
- how evaluation functions and simple AIs operate  

Emphasis is on correctness, clarity, and extensibility.

---

## 🙋‍♂️ Author

**YY Ju (Justin Yun)**  
Python Chess Engine Project
