"""Rebuild 5 - Words to CAD: turn a plain sentence into a checked, parametric OpenSCAD file.

    python rebuild/spec_to_cad.py "tray 80 x 50 x 25 mm, wall 2, 3 compartments"
    python rebuild/spec_to_cad.py "box 60x40x30 mm with 2 holes of 4.4 mm"

Rules read the sentence, not an AI, so the same words always give the same part. To use a
language model instead, ask it for the JSON printed below and pass that through check().
Whatever the source, only checked numbers ever reach the CAD script.
"""
import argparse
import json
import re
from pathlib import Path

LIMITS = {"length": (10, 256), "width": (10, 256), "height": (3, 256), "wall": (0.8, 10),
          "compartments": (1, 12), "holes": (0, 8), "hole": (1, 50)}

SCAD = """// Made by spec_to_cad.py from: {text}
length = {length}; width = {width}; height = {height};
wall = {wall}; compartments = {compartments}; holes = {holes}; hole = {hole};
$fn = 48;
cell = (length - wall * (compartments + 1)) / compartments;
difference() {{
  cube([length, width, height]);
  for (i = [0 : compartments - 1])
    translate([wall + i * (cell + wall), wall, wall]) cube([cell, width - 2 * wall, height]);
  if (holes > 0) for (i = [1 : holes])                 // through the front wall
    translate([length * i / (holes + 1), -1, height / 2])
      rotate([-90, 0, 0]) cylinder(d = hole, h = wall + 2);
}}
"""


def understand(text):
    t = text.lower().replace("×", "x")
    size = re.search(r"(\d+\.?\d*)\s*x\s*(\d+\.?\d*)\s*x\s*(\d+\.?\d*)\s*(cm|mm)?", t)
    if not size:
        raise ValueError("give the size as length x width x height")
    k = 10 if size[4] == "cm" else 1
    spec = dict(zip(("length", "width", "height"), (float(v) * k for v in size.groups()[:3])))

    def find(pattern, default):
        m = re.search(pattern, t)
        return float(m[1]) if m else default
    spec["wall"] = find(r"walls?\s*(?:of\s*)?(\d+\.?\d*)", 1.6)
    spec["compartments"] = int(find(r"(\d+)\s*compartments?", 1))
    spec["holes"] = int(find(r"(\d+)\s*holes?", 0))
    spec["hole"] = find(r"holes?\s*(?:of\s*)?(\d+\.?\d*)\s*mm", 4.4)
    return spec


def check(spec):
    """Refuse anything unknown, missing or impossible. This is the safety gate."""
    if set(spec) != set(LIMITS):
        raise ValueError(f"expected exactly these values: {', '.join(LIMITS)}")
    for name, (low, high) in LIMITS.items():
        if type(spec[name]) not in (int, float) or not low <= spec[name] <= high:
            raise ValueError(f"{name} must be a number from {low} to {high}")
    if (spec["length"] - spec["wall"] * (spec["compartments"] + 1)) / spec["compartments"] < 5:
        raise ValueError("the compartments would be narrower than 5 mm")
    if spec["holes"] and spec["hole"] > spec["height"] - 2 * spec["wall"]:
        raise ValueError("the holes are too large for this height")
    return spec


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("-o", "--output", type=Path, default=Path("part.scad"))
    a = ap.parse_args()
    try:
        spec = check(understand(a.text))
    except ValueError as e:
        raise SystemExit(f"Please change the description: {e}") from None
    print(json.dumps(spec))
    a.output.write_text(SCAD.format(text=re.sub(r"\s+", " ", a.text), **spec), encoding="utf-8")
    print(f"Wrote {a.output}. Next: openscad -o part.stl {a.output}")
