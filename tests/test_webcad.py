import io
import sys
from pathlib import Path

import pytest
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "webcad"))
import app as webcad  # noqa: E402

web = webcad.app.test_client()


@pytest.mark.parametrize("query, size", [("", (80, 51.0, 25)), ("hole=0&text=&length=40", (40, 50, 25))])
def test_download_is_a_valid_model(query, size):
    r = web.get("/model.stl?" + query)
    assert r.status_code == 200
    m = trimesh.load(io.BytesIO(r.data), file_type="stl")
    assert m.is_watertight and m.volume > 0
    assert m.extents == pytest.approx(size, abs=0.65)


def test_hole_has_the_requested_diameter():
    def volume(hole):
        r = web.get(f"/model.stl?text=&hole={hole}")
        return trimesh.load(io.BytesIO(r.data), file_type="stl").volume
    assert volume(0) - volume(10) == pytest.approx(3.1416 * 25 * 2, rel=0.02)      # 2 mm wall


@pytest.mark.parametrize("query", ["length=nan", "length=9999", "wall=x", "hole=24", "text=%3Cb%3E"])
def test_bad_input_is_refused(query):
    assert web.get("/model.stl?" + query).status_code == 400
