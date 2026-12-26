"""Read a sliced file and explain it: settings, time, filament, moves, tool changes, warnings.

    python tools/gcode_report.py part.gcode
    python tools/gcode_report.py part.gcode --compare other.gcode --json

Works on G-code from Creality Print, OrcaSlicer, PrusaSlicer and Cura. Nothing is changed.
"""
import argparse
import json
import re
from pathlib import Path

KNOWN = {"estimated printing time (normal mode)": "time", "TIME": "time",
         "total estimated time": "time", "filament used [g]": "filament_g",
         "total filament used [g]": "total_g", "layer_height": "layer_height",
         "nozzle_temperature": "nozzle", "hot_plate_temp": "bed", "filament_type": "material",
         "printer_model": "printer", "sparse_infill_density": "infill", "wall_loops": "walls",
         "gcode_flavor": "flavor", "enable_support": "support"}
LIMIT = (260, 260, 260)
MOVE = re.compile(r"([XYZEFIJ])(-?\d*\.?\d+)")


def analyse(path):
    facts = {"file": Path(path).name}
    low, high = [1e9] * 3, [-1e9] * 3
    pos, absolute, extruder_absolute, last_e = [0.0, 0.0, 0.0], True, True, 0.0
    count = {"lines": 0, "print_moves": 0, "arcs": 0, "layers": 0, "tool_changes": 0}
    tools, other = [], {}
    fastest = 0.0
    hottest = 0.0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            count["lines"] += 1
            code, _, comment = line.partition(";")
            code = code.strip()
            if not code:
                text = comment.strip()
                if text in ("LAYER_CHANGE",) or text.startswith("LAYER:"):
                    count["layers"] += 1
                for sep in ("=", ":"):
                    key, found, value = text.partition(sep)
                    if found and key.strip() in KNOWN:
                        facts.setdefault(KNOWN[key.strip()], value.strip())
                        break
                continue
            word = code.split()[0].upper()
            if word in ("G0", "G1", "G2", "G3"):
                values = {k: float(v) for k, v in MOVE.findall(code[len(word):].upper())}
                for i, axis in enumerate("XYZ"):
                    if axis in values:
                        pos[i] = values[axis] if absolute else pos[i] + values[axis]
                e = values.get("E")
                pushes = e is not None and (e > last_e if extruder_absolute else e > 0)
                if e is not None and extruder_absolute:
                    last_e = e
                if pushes and ("X" in values or "Y" in values):
                    count["print_moves"] += 1
                    for i in range(3):
                        low[i], high[i] = min(low[i], pos[i]), max(high[i], pos[i])
                count["arcs"] += word in ("G2", "G3")
                fastest = max(fastest, values.get("F", 0) / 60)
            elif word in ("G90", "G91"):
                absolute = extruder_absolute = word == "G90"
            elif word in ("M82", "M83"):
                extruder_absolute = word == "M82"
            elif word == "G92":
                last_e = float((re.search(r"E(-?[\d.]+)", code) or [0, last_e])[1])
            elif re.fullmatch(r"T\d+", word):
                tools.append(int(word[1:]))
            else:
                other[word] = other.get(word, 0) + 1
                if word in ("M104", "M109") and (m := re.search(r"S(\d+)", code)):
                    hottest = max(hottest, float(m[1]))
    count["tool_changes"] = max(0, len(tools) - 1)
    facts.update(count, tools=sorted(set(tools)), top_speed_mm_s=round(fastest), hottest_c=hottest,
                 other_commands=dict(sorted(other.items(), key=lambda x: -x[1])[:12]))
    if count["print_moves"]:
        facts["printed_area_mm"] = [[round(v, 1) for v in low], [round(v, 1) for v in high]]
    facts["warnings"] = warnings(facts, low, high)
    return facts


def warnings(facts, low, high):
    out = []
    if not facts["print_moves"]:
        out.append("no printing moves were found")
    elif any(v < -5 for v in low[:2]) or any(h > m + 5 for h, m in zip(high, LIMIT)):
        out.append("printing moves reach outside the K2's 260 mm build volume")
    if facts["hottest_c"] > 300:
        out.append("asks for more than 300 C")
    if "klipper" not in facts.get("flavor", "klipper").lower():
        out.append(f"written for '{facts['flavor']}' firmware, the K2 profile uses klipper")
    if "printer" in facts and "K2" not in facts["printer"]:
        out.append(f"sliced for another printer: {facts['printer']}")
    if not any(k.startswith(("START_PRINT", "PRINT_START", "G28")) for k in facts["other_commands"]):
        out.append("no homing or start macro was found among the most used commands; check the start")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--compare", type=Path)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    first = analyse(a.file)
    second = analyse(a.compare) if a.compare else None
    if a.json:
        print(json.dumps([first, second] if second else first, indent=2))
        return
    for key, value in first.items():
        if key == "warnings":
            continue
        if second is None:
            print(f"{key:<18}{value}")
        elif second.get(key) != value:
            print(f"{key:<18}{str(value)[:44]:<46}{str(second.get(key))[:44]}")
    for report in filter(None, (first, second)):
        for w in report["warnings"]:
            print(f"CHECK {report['file']}: {w}")


if __name__ == "__main__":
    main()
