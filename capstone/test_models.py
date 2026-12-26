import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import build  # noqa: E402


def test_parts_are_closed_and_fit_the_printer():
    for _, mesh, _ in build():
        assert mesh.is_watertight and mesh.volume > 0
        assert max(mesh.extents) <= 250


def test_colours_sit_exactly_on_the_plate():
    base, border, text = [mesh for _, mesh, _ in build()]
    assert border.bounds[0][2] == pytest.approx(base.bounds[1][2])
    assert text.bounds[0][2] == pytest.approx(base.bounds[1][2])
    assert (text.bounds[0][:2] > border.bounds[0][:2]).all()


def test_too_long_text_is_refused():
    with pytest.raises(ValueError):
        build("A VERY LONG WORKSHOP NAME")
