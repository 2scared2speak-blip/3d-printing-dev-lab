"""App 6 - A web dashboard for this device: storage, uptime and your newest model files.

    python app06_local_dashboard.py --folder ~/3d-printing-dev-lab/models
Then open http://127.0.0.1:8000 in the phone's browser.
"""
import argparse
import shutil
import sys
import time
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

START = time.time()


def page(folder):
    disk = shutil.disk_usage(folder)
    files = sorted((f for f in folder.rglob("*") if f.suffix.lower() in (".stl", ".3mf", ".gcode")),
                   key=lambda f: -f.stat().st_mtime)[:12]
    rows = "".join(f"<tr><td>{escape(f.name)}<td>{f.stat().st_size / 1024:.0f} KB<td>"
                   f"{time.strftime('%d %b %H:%M', time.localtime(f.stat().st_mtime))}"
                   for f in files)
    return f"""<!doctype html><meta charset=utf-8><meta name=viewport
content="width=device-width"><meta http-equiv=refresh content=30><title>My device</title>
<style>body{{font:16px system-ui;max-width:600px;margin:20px auto;padding:0 16px}}
td{{padding:6px 12px 6px 0;border-bottom:1px solid #ddd}}</style><h1>My device</h1>
<p>Python {sys.version.split()[0]}, dashboard up {(time.time() - START) / 60:.0f} min</p>
<p>Storage: {disk.free / 1e9:.1f} GB free of {disk.total / 1e9:.0f} GB</p>
<h2>Newest models</h2><table>{rows or '<tr><td>No model files yet'}</table>"""


def make_server(folder, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            data = page(folder).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--folder", type=Path, default=Path.cwd())
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    print(f"Open http://127.0.0.1:{a.port}   Ctrl+C stops it")
    try:
        make_server(a.folder, a.port).serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
