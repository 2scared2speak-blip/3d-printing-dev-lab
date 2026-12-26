"""App 2 - Sort a folder of downloads into models, gcode, images and documents.

It shows a plan first and moves nothing until you add --apply. An undo file is written.
"""
import argparse
import json
import shutil
import time
from pathlib import Path

GROUPS = {"models": {".stl", ".3mf", ".step", ".stp", ".obj", ".scad"},
          "gcode": {".gcode", ".gco"}, "images": {".jpg", ".jpeg", ".png", ".webp"},
          "documents": {".pdf", ".txt", ".md", ".csv"}, "archives": {".zip", ".7z", ".gz"}}


def plan(folder):
    moves = []
    for f in sorted(folder.iterdir()):
        group = next((g for g, ext in GROUPS.items() if f.suffix.lower() in ext), None)
        if not f.is_file() or group is None or f.name.startswith("undo-"):
            continue
        target, n = folder / group / f.name, 1
        while target.exists() or any(target == t for _, t in moves):      # never overwrite
            target, n = folder / group / f"{f.stem}-{n}{f.suffix}", n + 1
        moves.append((f, target))
    return moves


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--apply", action="store_true", help="really move the files")
    ap.add_argument("--undo", type=Path, help="undo file from an earlier run")
    a = ap.parse_args()
    if a.undo:
        for old, new in json.loads(a.undo.read_text(encoding="utf-8")):
            if Path(new).exists() and not Path(old).exists():
                shutil.move(new, old)
                print("restored", Path(old).name)
        return
    moves = plan(a.folder)
    for old, new in moves:
        print(f"{old.name}  ->  {new.parent.name}/{new.name}")
    if not a.apply:
        print(f"{len(moves)} files would move. Add --apply to do it.")
        return
    undo = a.folder / f"undo-{time.strftime('%Y%m%d-%H%M%S')}.json"
    undo.write_text(json.dumps([(str(o), str(n)) for o, n in moves]), encoding="utf-8")
    for old, new in moves:
        new.parent.mkdir(exist_ok=True)
        shutil.move(old, new)
    print(f"Moved {len(moves)} files. To go back: --undo {undo}")


if __name__ == "__main__":
    main()
