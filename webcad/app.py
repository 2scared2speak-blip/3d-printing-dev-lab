"""Browser-based parametric CAD: set the sizes on your phone, see the part, download the STL.

    python webcad/app.py            then open http://127.0.0.1:8085
"""
import argparse
import io
import sys
from pathlib import Path

from flask import Flask, jsonify, request, send_file

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab3d import check, cylinder, difference, extrude, move, rotate, rounded_box, text_polys, text_width, union  # noqa: E402

LIMITS = {"length": (15, 256), "width": (15, 256), "height": (5, 256), "wall": (0.8, 8),
          "hole": (0, 60), "compartments": (1, 10)}
DEFAULTS = {"length": 80, "width": 50, "height": 25, "wall": 2, "hole": 5, "compartments": 2,
            "text": "K2"}


def read(form):
    """Turn the form into safe numbers, or say what is wrong."""
    p = {}
    for name, (low, high) in LIMITS.items():
        try:
            p[name] = float(form.get(name, DEFAULTS[name]))
        except ValueError:
            raise ValueError(f"{name} must be a number") from None
        if not low <= p[name] <= high:                      # also refuses 'nan'
            raise ValueError(f"{name} must be between {low} and {high}")
    p["compartments"] = int(p["compartments"])
    p["text"] = form.get("text", DEFAULTS["text"])[:20]
    if p["hole"] and p["hole"] > p["height"] - 2 * p["wall"]:
        raise ValueError("the hole is too large for this height")
    if (p["length"] - p["wall"] * (p["compartments"] + 1)) / p["compartments"] < 5:
        raise ValueError("compartments would be narrower than 5 mm")
    return p


def build(p):
    """A tray with compartments, a cable hole through the back wall and raised text in front."""
    length, width, height, wall = p["length"], p["width"], p["height"], p["wall"]
    n = p["compartments"]
    cell = (length - wall * (n + 1)) / n
    cuts = [move(rounded_box(cell, width - 2 * wall, height, 1.5),
                 (-length / 2 + wall + cell / 2 + i * (cell + wall), 0, wall)) for i in range(n)]
    if p["hole"]:
        drill = rotate(cylinder(p["hole"], wall * 4), 90, "x")
        cuts.append(move(drill, (-length / 2 + wall + cell / 2, width / 2 + wall, height / 2 + wall / 2)))
    body = difference(rounded_box(length, width, height, 3), *cuts)
    if p["text"].strip():
        size = min(height * 0.5, 12)
        size *= min(1, (length - 10) / max(1, text_width(p["text"], size)))
        flat = extrude(text_polys(p["text"], size), 1.0)
        # Turn the flat text upright so that it faces the front and sinks 0.4 mm into the wall.
        standing = move(rotate(flat, 90, "x"), (0, -width / 2 + 0.4, height / 2))
        body = union(body, standing)
    return body


PAGE = (Path(__file__).parent / "page.html")
app = Flask(__name__)


@app.get("/")
def home():
    return PAGE.read_text(encoding="utf-8")


@app.get("/model.stl")
def model():
    try:
        mesh = build(read(request.args))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    problems = check(mesh)["problems"]
    if problems:
        return jsonify(error="; ".join(problems)), 422
    return send_file(io.BytesIO(mesh.export(file_type="stl")), mimetype="model/stl",
                     as_attachment=True, download_name="tray.stl")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8085)
    app.run(host="127.0.0.1", port=ap.parse_args().port)
