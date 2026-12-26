import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "rebuild"), str(ROOT / "experiments")]
import compare_layers  # noqa: E402
import gyroid  # noqa: E402
import mini_assistant  # noqa: E402
import mini_cad  # noqa: E402
import mini_slicer  # noqa: E402
import nonplanar_view  # noqa: E402
import print_inspector  # noqa: E402
import spec_to_cad  # noqa: E402
import topology  # noqa: E402


def area(loop):
    x, y = loop.T
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y)) / 2


def test_slicer_areas_add_up_to_the_volume():
    ball = trimesh.creation.icosphere(subdivisions=3, radius=10)
    h = 0.5
    total = sum(area(p) * h for z in np.arange(-10 + h / 2, 10, h) for p in mini_slicer.slice_layer(ball, z))
    assert total == pytest.approx(ball.volume, rel=0.01)


def test_slicer_finds_holes_and_infill_avoids_them():
    ring = trimesh.creation.annulus(5, 10, 4)
    loops = mini_slicer.slice_layer(ring, 0)
    assert len(loops) == 2
    for a, b in mini_slicer.infill(loops, 2, 30):
        assert np.linalg.norm((a + b) / 2) > 5


def test_adaptive_layers_reach_the_top():
    ball = trimesh.creation.icosphere(subdivisions=3, radius=10)
    h = mini_slicer.adaptive_heights(ball)
    assert sum(h) == pytest.approx(ball.extents[2]) and min(h) < 0.15 < max(h)


def test_mini_cad_follows_parameters():
    design = json.loads((ROOT / "rebuild/bracket.json").read_text())
    assert mini_cad.build(design).extents[0] == pytest.approx(60, abs=0.01)
    longer = mini_cad.build(design, {"length": 90})
    assert longer.extents[0] == pytest.approx(90, abs=0.01) and longer.is_watertight
    # Two 4.4 mm holes through a 4 mm plate must remove 2 * pi * 2.2^2 * 4 mm3.
    solid = mini_cad.build({**design, "steps": design["steps"][:2]})
    removed = solid.volume - mini_cad.build(design).volume
    assert removed == pytest.approx(2 * np.pi * 2.2 ** 2 * 4, rel=0.01)
    with pytest.raises(ValueError):
        mini_cad.build(design, {"lenght": 90})


def test_spec_to_cad():
    s = spec_to_cad.check(spec_to_cad.understand("tray 8 x 5 x 2.5 cm, wall 2, 3 compartments"))
    assert (s["length"], s["wall"], s["compartments"]) == (80, 2, 3)
    for bad in ("tray 900 x 50 x 20 mm", "a nice tray", "tray 30x30x20, 12 compartments"):
        with pytest.raises(ValueError):
            spec_to_cad.check(spec_to_cad.understand(bad))
    with pytest.raises(ValueError):
        spec_to_cad.check({**s, "length": "80; import"})


def test_assistant_asks_and_restores(tmp_path):
    f = tmp_path / "a.py"
    f.write_text("x = 1\n")

    def model(_):
        return "```python\nx = 2\n```"
    ok, bad = [sys.executable, "-c", ""], [sys.executable, "-c", "raise SystemExit(1)"]
    assert mini_assistant.edit(f, "", model, lambda _: "no") == "refused" and "1" in f.read_text()
    assert mini_assistant.edit(f, "", model, lambda _: "yes", bad) == "restored" and "1" in f.read_text()
    assert mini_assistant.edit(f, "", model, lambda _: "yes", ok) == "kept" and "2" in f.read_text()


def test_project_browser(tmp_path):
    from project_browser import create_app

    def git(*a):
        subprocess.run(["git", "-C", tmp_path, "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                       check=True, capture_output=True)
    git("init", "-q")
    (tmp_path / "a.txt").write_text("<script>hello")
    (tmp_path / "secret.txt").write_text("untracked")
    git("add", "a.txt")
    git("commit", "-qm", "first")
    web = create_app(tmp_path).test_client()
    assert "&lt;script&gt;hello" in web.get("/file/a.txt").text
    assert web.get("/file/secret.txt").status_code == 404
    assert web.get("/file/../secret.txt").status_code == 404
    assert "first" in web.get("/log").text


def test_gyroid_is_printable():
    saved = io.BytesIO(gyroid.build(size=20, cell=10, wall=1.4, step=0.75).export(file_type="stl"))
    m = trimesh.load(saved, file_type="stl")            # as a slicer would see it
    assert m.is_watertight and m.volume > 0
    ball = gyroid.mesh_from(lambda p: 10 - np.linalg.norm(p, axis=1), np.full(3, -11.0), np.full(3, 11.0), 0.7)
    assert ball.is_watertight and ball.volume == pytest.approx(4 / 3 * np.pi * 1000, rel=0.02)


def test_nonplanar_collision_check():
    x = np.linspace(0, 80, 800)
    gentle, steep = (nonplanar_view.surface(x, a, 40) for a in (1.5, 8))
    tip, gap = nonplanar_view.clearance(x, gentle, 30)
    assert 0.05 < tip < 0.2 and gap > -0.02
    assert nonplanar_view.clearance(x, steep, 30)[1] < -0.5


def test_topology_gets_stiffer():
    x, history = topology.optimise(24, 12, 0.5, steps=12)
    assert history[-1] < history[0] / 2 and x.mean() == pytest.approx(0.5, abs=0.02)


def test_strategies_rank_as_expected():
    m = trimesh.creation.icosphere(subdivisions=3, radius=10)
    fine = compare_layers.measure(m, [0.12] * 167, 15)
    coarse = compare_layers.measure(m, [0.28] * 71, 15)
    assert fine["minutes"] > coarse["minutes"] and fine["step_mm"] < coarse["step_mm"]


def test_inspector_notices_a_change():
    a = np.zeros((240, 320))
    b = a.copy()
    b[100:180, 100:200] = 3
    assert print_inspector.compare(a, a)[1] == 0 and print_inspector.compare(a, b)[1] > 0.08
