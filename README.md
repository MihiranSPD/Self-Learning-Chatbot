# Self-Learning AI Chatbot (with Math Engine)

An interactive command-line chatbot written in Python that learns new responses on the fly, saves them persistently in `memory.json`, finds close matches for similar inputs, and evaluates math expressions safely without using `eval()`.

## Features
- **Interactive Self-Learning:** When the bot doesn't recognize an input, you can teach it a response or type `skip` to ignore it.
- **Persistent JSON Memory:** Learned prompt-response pairs are saved to `memory.json` and loaded automatically on startup.
- **Fuzzy Input Matching:** Uses `difflib.get_close_matches` (with a `0.75` similarity cutoff) so slightly different phrasing can still match saved memory.
- **Safe AST Math Engine:** Parses and evaluates math expressions using Python's `ast` module rather than `eval()`, with division-by-zero handling.
- **Natural Math & Functions:** Supports prefixes like `what is`, `calculate`, `calc`, and `solve`, `^` for exponents, `x` between numbers for multiplication (e.g., `5x3`), constants (`pi`, `e`), and functions (`sqrt`, `abs`, `round`, `sin`, `cos`, `tan` in degrees, `log10`, `ln`, `factorial`).

## Project Structure
- `chatbot.py` — Main chatbot loop, AST math evaluator, fuzzy memory matcher, and JSON persistence logic
- `memory.json` — JSON file storing learned responses across sessions (created/updated automatically)

## How to Run
```bash
python chatbot.py
