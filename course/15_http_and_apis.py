"""Lesson 15 - HTTP and JSON APIs. Ask a server a question. This one runs inside the script."""
import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


class PretendPrinter(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"result": {"status": {"extruder": {"temperature": 219.8}}}}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


server = HTTPServer(("127.0.0.1", 0), PretendPrinter)       # port 0 means any free port
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/printer/objects/query?extruder"
with urllib.request.urlopen(url, timeout=5) as reply:        # always set a timeout
    data = json.load(reply)
print("HTTP status:", reply.status)
print("Nozzle:", data["result"]["status"]["extruder"]["temperature"], "C")
server.shutdown()
