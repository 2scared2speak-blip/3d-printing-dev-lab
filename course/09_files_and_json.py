"""Lesson 9 - Files and JSON. Keep data after the program ends."""
import json
import tempfile
from pathlib import Path

folder = Path(tempfile.mkdtemp())           # use Path("settings") in your own project
file = folder / "print_settings.json"
settings = {"material": "PLA", "nozzle": 220, "bed": 50, "walls": 2}

file.write_text(json.dumps(settings, indent=2), encoding="utf-8")
loaded = json.loads(file.read_text(encoding="utf-8"))
loaded["walls"] = 4
print(file.name, "holds", len(file.read_text(encoding="utf-8")), "characters")
print("Read back and changed:", loaded)
