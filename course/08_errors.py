"""Lesson 8 - Errors. Expect bad input and explain it, instead of crashing."""


def read_size(text):
    value = float(text)                     # raises ValueError when text is not a number
    if value <= 0:
        raise ValueError("size must be more than zero")
    return value


for text in ("42", "forty", "-3"):
    try:
        print(f"{text!r}: {read_size(text)} mm")
    except ValueError as problem:
        print(f"{text!r}: not usable ({problem})")
