import importlib
import json
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "termux_apps"))


def app(name):
    return importlib.import_module(name)


def run(*args, **kw):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, **kw)


def test_calculator_works_and_refuses_code():
    c = app("app01_calculator")
    assert c.answer("(20 + 5) * 2") == "50"
    assert c.answer("mm 1") == "25.400 mm"
    for bad in ("__import__('os').system('ls')", "open('x')", "2 ** 9999"):
        with pytest.raises(ValueError):
            c.calculate(bad)


def test_organizer_plans_moves_and_undoes(tmp_path):
    for n in ("a.stl", "b.gcode", "keep.xyz"):
        (tmp_path / n).write_text("x")
    script = ROOT / "termux_apps/app02_file_organizer.py"
    run(script, tmp_path)
    assert (tmp_path / "a.stl").exists(), "planning must not move anything"
    run(script, tmp_path, "--apply")
    assert (tmp_path / "models/a.stl").exists() and (tmp_path / "keep.xyz").exists()
    run(script, tmp_path, "--undo", next(tmp_path.glob("undo-*.json")))
    assert (tmp_path / "a.stl").exists() and (tmp_path / "b.gcode").exists()


def test_json_viewer_path():
    v = app("app04_json_viewer")
    data = {"jobs": [{"name": "cube"}]}
    assert v.pick(data, "jobs.0.name") == "cube"
    assert list(v.tree(data))[0] == "jobs  (1 items)"


def test_print_log(tmp_path):
    env = {**__import__("os").environ, "PRINT_LOG": str(tmp_path / "l.db")}
    script = ROOT / "termux_apps/app05_print_log.py"
    run(script, "add", "cube", "pla", "3.6", env=env)
    run(script, "add", "case", "tpu", "14", "--failed", env=env)
    assert "cube" in run(script, "list", env=env).stdout
    assert "0 % succeeded" in run(script, "stats", env=env).stdout


def test_dashboard_answers(tmp_path):
    (tmp_path / "<b>.stl" if sys.platform != "win32" else tmp_path / "b.stl").write_text("x")
    server = app("app06_local_dashboard").make_server(tmp_path, 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/") as r:
        text = r.read().decode()
    server.shutdown()
    server.server_close()
    assert ".stl" in text and "<b>.stl" not in text


def test_repo_manager(tmp_path):
    repo = tmp_path / "demo"
    subprocess.run(["git", "init", "-q", repo], check=True)
    (repo / "x.txt").write_text("x")
    s = app("app07_repo_manager").state(repo)
    assert s["changed"] == 1 and s["advice"] == "commit your changes"


def test_tray_limits():
    a = app("app08_stl_generator")
    assert a.tray(60, 40, 25).is_watertight
    with pytest.raises(ValueError):
        a.tray(5, 40, 25)


def test_assistant_needs_yes(tmp_path):
    a = app("app10_assistant")
    task = {"run": [sys.executable, "-c", "print(1)"]}
    assert a.run(task, ask=lambda _: "no", log=tmp_path / "l") is None
    assert a.run(task, ask=lambda _: "yes", log=tmp_path / "l") == 0
    bad = tmp_path / "t.json"
    bad.write_text(json.dumps({"x": {"about": "", "run": "rm -rf"}}))
    with pytest.raises(ValueError):
        a.load(bad)


def test_validator_finds_a_broken_model(tmp_path):
    import trimesh
    good = trimesh.creation.box((20, 20, 20))
    good.export(tmp_path / "good.stl")
    script = ROOT / "scripts/validate_models.py"
    assert run(script, tmp_path).returncode == 0
    trimesh.Trimesh(good.vertices, good.faces[:-1]).export(tmp_path / "open.stl")
    result = run(script, tmp_path)
    assert result.returncode == 1 and "not watertight" in result.stdout
