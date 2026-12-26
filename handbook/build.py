"""Build the PDF files: python handbook/build.py [name.typ]"""
import sys
import time
from pathlib import Path

import typst

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"main.typ": "3d-printing-development-lab.pdf", "cheatsheet.typ": "command-cheat-sheet.pdf"}
for name in sys.argv[1:] or NAMES:
    start = time.time()
    target = ROOT / "handbook" / NAMES.get(name, Path(name).stem + ".pdf")
    try:
        typst.compile(str(ROOT / "handbook" / name), output=str(target), root=str(ROOT))
    except typst.TypstError as error:
        sys.exit(error.diagnostic or str(error))
    print(f"{target.name}: {target.stat().st_size / 1e6:.1f} MB in {time.time() - start:.0f} s")
