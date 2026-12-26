"""Send a sliced file to the printer's storage. Kept apart from the read-only code on purpose.

It asks before sending, refuses to replace a file, and never starts a print: start the job
yourself on the printer's screen, where you can also check the CFS filament mapping.
"""
import json
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from .moonraker import Moonraker, PrinterError


def upload(cfg, path, confirm=input):
    path = Path(path)
    if path.suffix.lower() not in (".gcode", ".gco", ".g"):
        raise SystemExit("Only sliced G-code files can be sent.")
    data = path.read_bytes()
    existing = {f.get("path") for f in Moonraker(cfg.host, cfg.http_port, cfg.timeout,
                                                 cfg.api_key).get("/server/files/list")}
    if path.name in existing:
        raise SystemExit(f"{path.name} is already on the printer. Rename your file first.")
    print(f"File: {path.name} ({len(data) / 1e6:.1f} MB)\nTo:   {cfg.host}\n"
          "This stores the file. It does not start a print.")
    if confirm("Type SEND to continue: ").strip() != "SEND":
        print("Nothing was sent.")
        return False
    edge = uuid.uuid4().hex
    body = (f'--{edge}\r\nContent-Disposition: form-data; name="root"\r\n\r\ngcodes\r\n'
            f'--{edge}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + \
        f"\r\n--{edge}--\r\n".encode()
    headers = {"Content-Type": f"multipart/form-data; boundary={edge}"}
    if cfg.api_key:
        headers["X-Api-Key"] = cfg.api_key
    request = urllib.request.Request(f"http://{cfg.host}:{cfg.http_port}/server/files/upload",
                                     data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=300) as reply:
            stored = json.loads(reply.read()).get("item", {}).get("path", path.name)
    except (urllib.error.URLError, OSError) as e:
        raise PrinterError(f"upload failed: {e}") from None
    print(f"Stored as {stored}. Start it from the printer's screen when you are ready.")
    return True
