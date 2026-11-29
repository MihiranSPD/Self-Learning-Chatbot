import ast
import json
import math
import os
import re
from difflib import get_close_matches

MEMORY_FILE = "memory.json"

SAFE_OPERATORS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b if b != 0 else float("nan"),
    ast.FloorDiv: lambda a, b: a // b if b != 0 else float("nan"),
    ast.Mod: lambda a, b: a % b if b != 0 else float("nan"),
    ast.Pow: lambda a, b: a**b,
    ast.UAdd: lambda a: +a,
    ast.USub: lambda a: -a,
}

SAFE_FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "log10": math.log10,
    "ln": math.log,
    "factorial": math.factorial,
}

SAFE_CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def eval_math_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name) and node.id in SAFE_CONSTANTS:
        return SAFE_CONSTANTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
        return SAFE_OPERATORS[type(node.op)](eval_math_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
        left = eval_math_node(node.left)
        right = eval_math_node(node.right)
        return SAFE_OPERATORS[type(node.op)](left, right)
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in SAFE_FUNCTIONS
    ):
        args = [eval_math_node(arg) for arg in node.args]
        return SAFE_FUNCTIONS[node.func.id](*args)
    raise ValueError("Unsupported math expression")


def try_calculate(text):
    """Return a formatted math result if text is a valid math expression, else None."""
    expr = text.lower().strip()

    # Allow natural phrases like "what is 15 * 4" or "calculate (10 + 5) / 3"
    expr = re.sub(r"^(what is|calculate|calc|solve)\s+", "", expr)
    expr = expr.rstrip("?=")

    # Support ^ for exponent and x for multiplication between numbers (e.g. 5x3)
    expr = expr.replace("^", "**")
    expr = re.sub(r"(?<=\d)\s*x\s*(?=\d)", "*", expr)

    # Quick filter so normal words don't get treated as math
    if not re.search(r"[\d+\-*/^%()]|\b(pi|e|sqrt|sin|cos|tan|log10|ln|abs|round|factorial)\b", expr):
        return None

    try:
        tree = ast.parse(expr, mode="eval")
        result = eval_math_node(tree.body)
        if isinstance(result, float):
            if math.isnan(result):
                return "Cannot divide by zero."
            if result.is_integer():
                return str(int(result))
            return str(round(result, 6))
        return str(result)
    except Exception:
        return None


def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return {}
    return {}


def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


def find_best_match(user_input, questions):
    matches = get_close_matches(user_input, questions, n=1, cutoff=0.75)
    return matches[0] if matches else None


def run_chatbot():
    memory = load_memory()
    print("=== Self-Learning AI Chatbot (with Math Engine) ===")
    print("Type 'exit' or 'quit' to stop chatting.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit"]:
            print("Bot: Goodbye! Memory saved.")
            break

        # 1. Check math first so you never have to teach arithmetic
        math_answer = try_calculate(user_input)
        if math_answer is not None:
            print(f"Bot: {math_answer}\n")
            continue

        # 2. Otherwise check saved JSON memory
        normalized_input = user_input.lower()
        best_match = find_best_match(normalized_input, list(memory.keys()))

        if best_match:
            print(f"Bot: {memory[best_match]}\n")
        else:
            print(f"Bot: I don't know what '{user_input}' means yet.")
            new_answer = input("Teach me what to reply (or type 'skip' to ignore): ").strip()

            if new_answer.lower() == "skip" or not new_answer:
                print("Bot: Skipped! Moving on.\n")
            else:
                memory[normalized_input] = new_answer
                save_memory(memory)
                print("Bot: Got it! I've saved that to my memory.\n")


if __name__ == "__main__":
    run_chatbot()