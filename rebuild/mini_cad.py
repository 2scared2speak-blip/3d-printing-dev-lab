"""Rebuild 2 - A small parametric CAD engine: a design is a text file of named numbers and steps.

    python rebuild/mini_cad.py rebuild/bracket.json
    python rebuild/mini_cad.py rebuild/bracket.json --set length=90 --set hole=5.4

Changing one parameter rebuilds the whole part, which is the core idea of every parametric CAD.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "termux_apps")]
from app01_calculator import calculate  # noqa: E402

from lab3d import box, cylinder, difference, intersection, move, on_bed, require_ok, rotate, rounded_box, union  # noqa: E402

SHAPES = {"box": (box, ("x", "y", "z")), "cylinder": (cylinder, ("d", "h")),
          "rounded_box": (rounded_box, ("x", "y", "z", "r"))}
ACTIONS = {"add": union, "cut": difference, "keep": intersection}


def value(expression, names):
    """Numbers stay numbers; text such as 'length/2 - margin' is worked out."""
    if isinstance(expression, (int, float)):
        return expression
    text = str(expression)
    for name in sorted(names, key=len, reverse=True):        # longest first: 'wall2' before 'wall'
        text = text.replace(name, f"({names[name]})")
    return calculate(text)


def build(design, changes=None):
    names = dict(design["parameters"])
    unknown = set(changes or {}) - set(names)
    if unknown:
        raise ValueError(f"no parameter called {', '.join(sorted(unknown))}")
    names.update(changes or {})
    names = {k: value(v, {n: x for n, x in names.items() if isinstance(x, (int, float))})
             for k, v in names.items()}
    solid = None
    for number, step in enumerate(design["steps"], 1):
        try:
            make, fields = SHAPES[step["shape"]]
            part = make(*[value(step[f], names) for f in fields])
            if "turn" in step:
                part = rotate(part, value(step["turn"], names), step.get("axis", "z"))
            part = move(part, [value(v, names) for v in step.get("at", [0, 0, 0])])
            solid = part if solid is None else ACTIONS[step.get("do", "add")](solid, part)
        except KeyError as e:
            raise ValueError(f"step {number}: {e} is missing or not known") from None
    return on_bed(solid)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", type=Path)
    ap.add_argument("--set", action="append", default=[], metavar="NAME=NUMBER")
    ap.add_argument("-o", "--output", type=Path)
    a = ap.parse_args()
    changes = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    try:
        mesh = build(json.loads(a.design.read_text(encoding="utf-8")), changes)
    except ValueError as e:
        raise SystemExit(f"Design problem: {e}") from None
    require_ok(mesh, a.design.stem)
    out = a.output or Path(a.design.stem + ".stl")
    mesh.export(out)
    print("Wrote", out)


if __name__ == "__main__":
    main()
