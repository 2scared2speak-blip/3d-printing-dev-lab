"""App 1 - Workshop calculator. Type maths, or 'grams 12.5 PLA', 'mm 1.25' (inches to mm)."""
import ast
import math
import operator
import sys

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
       ast.USub: operator.neg, ast.UAdd: operator.pos}
NAMES = {"pi": math.pi, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
         "radians": math.radians, "degrees": math.degrees}
DENSITY = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04, "ASA": 1.07, "TPU": 1.21}


def calculate(text):
    """Work out an expression safely: only numbers, the operators above and NAMES are allowed.

    eval() would run any Python that someone types or pastes. Walking the syntax tree does not.
    """
    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            a, b = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and abs(b) > 100:
                raise ValueError("exponent too large")
            return OPS[type(node.op)](a, b)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.operand))
        if isinstance(node, ast.Name) and node.id in NAMES and not callable(NAMES[node.id]):
            return NAMES[node.id]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in NAMES:
            return NAMES[node.func.id](*[walk(a) for a in node.args])
        raise ValueError("only numbers, + - * / ** % and " + ", ".join(NAMES))
    return walk(ast.parse(text, mode="eval").body)


def answer(line):
    words = line.split()
    if words[0] == "grams":
        material = words[2].upper() if len(words) > 2 else "PLA"
        return f"{float(words[1]) * math.pi * 0.875 ** 2 * DENSITY[material]:.2f} g of {material}"
    if words[0] == "mm":
        return f"{float(words[1]) * 25.4:.3f} mm"
    return f"{calculate(line):.6g}"


def main():
    if len(sys.argv) > 1:
        print(answer(" ".join(sys.argv[1:])))
        return
    print("Type a calculation, or q to leave.")
    while (line := input("> ").strip()) != "q":
        if line:
            try:
                print(answer(line))
            except (ValueError, KeyError, IndexError, SyntaxError, TypeError, ZeroDivisionError) as e:
                print("Cannot work that out:", e)


if __name__ == "__main__":
    main()
