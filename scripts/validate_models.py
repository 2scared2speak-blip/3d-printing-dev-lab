"""Check model files before printing or publishing them. Exit code 1 means a problem.

    python scripts/validate_models.py models
    python scripts/validate_models.py models --report report.json --max-size 260
"""
import argparse
import json
import sys
from pathlib import Path

import trimesh


def examine(path, limit):
    row = {"file": path.name, "problems": []}
    try:
        mesh = trimesh.load(path, force="mesh")
    except Exception as e:                          # a damaged file can fail in many ways
        row["problems"].append(f"cannot be read: {type(e).__name__}")
        return row
    if len(mesh.faces) == 0:
        row["problems"].append("contains no triangles")
        return row
    row["size_mm"] = [round(float(x), 2) for x in mesh.extents]
    row["triangles"] = len(mesh.faces)
    if not mesh.is_watertight:
        row["problems"].append("not watertight (holes or loose edges)")
    elif not mesh.is_winding_consistent or mesh.volume <= 0:
        row["problems"].append("some faces point the wrong way")
    else:
        row["volume_cm3"] = round(float(mesh.volume) / 1000, 2)
    if max(mesh.extents) > limit:
        row["problems"].append(f"larger than {limit:g} mm")
    if max(mesh.extents) < 3:
        row["problems"].append("under 3 mm in every direction, wrong units?")
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=[Path("models")], type=Path)
    ap.add_argument("--max-size", type=float, default=260)
    ap.add_argument("--report", type=Path)
    a = ap.parse_args()
    files = [f for p in a.paths for f in (sorted(p.rglob("*")) if p.is_dir() else [p])
             if f.suffix.lower() in (".stl", ".3mf", ".obj")]
    rows = [examine(f, a.max_size) for f in files]
    for r in rows:
        size = " x ".join(f"{x:g}" for x in r.get("size_mm", []))
        print(f"{'FAIL' if r['problems'] else 'ok':<5}{r['file']:<32}{size:<26}"
              f"{'; '.join(r['problems'])}")
    if a.report:
        a.report.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    bad = sum(bool(r["problems"]) for r in rows)
    print(f"{len(rows)} files checked, {bad} with problems")
    sys.exit(1 if bad or not rows else 0)


if __name__ == "__main__":
    main()
