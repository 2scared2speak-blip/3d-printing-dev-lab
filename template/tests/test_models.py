import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import tray  # noqa: E402


@pytest.mark.parametrize("size", [(60, 40, 25), (20, 20, 10), (200, 150, 60)])
def test_tray_is_printable(size):
    mesh = tray(*size)
    assert mesh.is_watertight and mesh.volume > 0
    assert mesh.extents == pytest.approx(size, abs=0.01)
    assert max(mesh.extents) <= 260


def test_impossible_sizes_are_refused():
    with pytest.raises(ValueError):
        tray(2, 40, 25)
