"""App 8 - Answer three questions, get a printable box as an STL.

    python app08_stl_generator.py               asks you
    python app08_stl_generator.py 60 40 25      no questions
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab3d import difference, move, require_ok, rounded_box  # noqa: E402

WALL = 1.6


def tray(length, width, height):
    if min(length, width) < 10 or height < 5 or max(length, width, height) > 256:
        raise ValueError("use 10 to 256 mm for length and width, 5 to 256 mm for height")
    outer = rounded_box(length, width, height, 4)
    inner = rounded_box(length - 2 * WALL, width - 2 * WALL, height, 2.4)
    return difference(outer, move(inner, (0, 0, WALL)))


def main():
    try:
        sizes = [float(v) for v in sys.argv[1:4]] or [
            float(input(f"{name} in mm: ")) for name in ("Length", "Width", "Height")]
        mesh = tray(*sizes)
    except (ValueError, TypeError) as e:
        raise SystemExit(f"Cannot make that: {e}") from None
    require_ok(mesh, "tray")
    name = "tray_" + "x".join(f"{s:g}" for s in sizes) + ".stl"
    mesh.export(name)
    print("Saved", Path(name).resolve())


if __name__ == "__main__":
    main()
