"""Look inside a 3MF file: objects, colours, settings. A 3MF is a ZIP archive with XML in it.

    python tools/inspect_3mf.py models/p10_multicolor_sign.3mf
    python tools/inspect_3mf.py project.3mf --settings layer_height,wall_loops
"""
import argparse
import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
MAX_BYTES = 300_000_000             # refuse archives that unpack to something absurd


def inspect(path):
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist()) > MAX_BYTES:
            raise ValueError("unpacks to more than 300 MB, not opening it")
        report = {"parts": [(i.filename, i.file_size) for i in z.infolist()], "colors": [],
                  "objects": [], "extruders": {}, "settings": {}}
        for name in (n for n in z.namelist() if n.endswith(".model")):
            data = z.read(name)
            if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
                raise ValueError("contains XML entities, which a 3MF never needs")
            root = ET.fromstring(data)
            report["unit"] = root.get("unit", "millimeter")
            for base in root.iter(CORE + "base"):
                report["colors"].append((base.get("name"), base.get("displaycolor")))
            for o in root.iter(CORE + "object"):
                report["objects"].append({
                    "id": o.get("id"), "name": o.get("name"),
                    "triangles": sum(1 for _ in o.iter(CORE + "triangle")),
                    "components": sum(1 for _ in o.iter(CORE + "component"))})
        if "Metadata/model_settings.config" in z.namelist():
            for part in ET.fromstring(z.read("Metadata/model_settings.config")).iter("part"):
                meta = {m.get("key"): m.get("value") for m in part.findall("metadata")}
                report["extruders"][meta.get("name", part.get("id"))] = meta.get("extruder")
        if "Metadata/project_settings.config" in z.namelist():
            report["settings"] = json.loads(z.read("Metadata/project_settings.config"))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--settings", default="layer_height,wall_loops,sparse_infill_density")
    a = ap.parse_args()
    try:
        r = inspect(a.file)
    except (zipfile.BadZipFile, ValueError, ET.ParseError) as e:
        raise SystemExit(f"Cannot read this 3MF: {e}") from None
    for name, size in r["parts"]:
        print(f"{size:>10,}  {name}")
    for o in r["objects"]:
        print(f"object {o['id']}: {o['name'] or 'unnamed'}, {o['triangles']} triangles, "
              f"{o['components']} components")
    for name, color in r["colors"]:
        print(f"colour {color}  {name}")
    for name, slot in r["extruders"].items():
        print(f"part '{name}' prints with filament {slot}")
    for key in a.settings.split(","):
        if key in r["settings"]:
            print(f"{key} = {r['settings'][key]}")
