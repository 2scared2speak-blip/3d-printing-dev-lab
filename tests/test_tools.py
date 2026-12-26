import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "experiments")]
import api_explorer  # noqa: E402
import csv_report  # noqa: E402
import find_printer  # noqa: E402
import fullcontrol_vase  # noqa: E402
import gcode_report  # noqa: E402
import inspect_3mf  # noqa: E402
import mini_events  # noqa: E402

GCODE = """; printer_model = Creality K2
; layer_height = 0.2
; gcode_flavor = klipper
START_PRINT EXTRUDER_TEMP=220 BED_TEMP=50
M83
T0
;LAYER_CHANGE
G1 X10 Y10 Z0.2 F12000
G1 X{x} Y10 E1.2 F6000
T1
G1 E-0.8
G2 X10 Y10 I-5 J0 E0.4
"""


def write(tmp_path, text):
    f = tmp_path / "a.gcode"
    f.write_text(text)
    return f


def test_gcode_report(tmp_path):
    r = gcode_report.analyse(write(tmp_path, GCODE.format(x=60)))
    assert (r["layers"], r["tool_changes"], r["print_moves"], r["arcs"]) == (1, 1, 2, 1)
    assert r["layer_height"] == "0.2" and r["top_speed_mm_s"] == 200 and r["warnings"] == []


def test_gcode_report_warns(tmp_path):
    text = GCODE.format(x=400).replace("Creality K2", "Other").replace("klipper", "marlin")
    assert len(gcode_report.analyse(write(tmp_path, text))["warnings"]) == 3


def test_3mf_inspector(tmp_path):
    script = ROOT / "projects/p10_multicolor_sign.py"
    subprocess.run([sys.executable, str(script)], check=True, capture_output=True)
    r = inspect_3mf.inspect(ROOT / "models/p10_multicolor_sign.3mf")
    assert len(r["colors"]) == 3 and set(r["extruders"].values()) == {"1", "2", "3"}
    bad = tmp_path / "bad.3mf"
    with zipfile.ZipFile(bad, "w") as z:
        z.writestr("3D/3dmodel.model", '<!DOCTYPE x [<!ENTITY a "b">]><model/>')
    with pytest.raises(ValueError):
        inspect_3mf.inspect(bad)


def test_version_difference():
    old = {"klipper": "1", "objects": ["a", "b"]}
    new = {"klipper": "2", "objects": ["b", "c"]}
    assert list(api_explorer.difference(old, new)) == ["klipper: 1 -> 2", "objects: removed a",
                                                       "objects: added c"]


def test_scanner_refuses_foreign_networks():
    assert find_printer.network("192.168.1.7/24").num_addresses == 256
    for bad in ("8.8.8.0/24", "10.0.0.0/8"):
        with pytest.raises(ValueError):
            find_printer.network(bad)


def test_csv_summary():
    rows = [{"s": "ok", "n": "2"}, {"s": "ok", "n": "3.5"}, {"s": "bad", "n": ""}]
    assert csv_report.summarise(rows, "s", "n") == {"ok": [2, 5.5, 0], "bad": [1, 0.0, 1]}


def test_broken_plugin_does_not_stop_others(capsys):
    bus, seen = mini_events.Bus(), []
    bus.subscribe("x", lambda **_: 1 / 0)
    bus.subscribe("x", lambda **d: seen.append(d))
    bus.publish("x", a=1)
    assert seen == [{"a": 1}] and "failed" in capsys.readouterr().out


def test_vase_path():
    f = fullcontrol_vase.facts(fullcontrol_vase.path(height=5))
    assert f["never_goes_down"] and f["size_mm"][2] == 5
