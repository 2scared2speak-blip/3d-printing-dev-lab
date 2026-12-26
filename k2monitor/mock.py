"""A pretend K2 for practice and testing. It answers like the real interfaces do.

    python -m k2monitor mock          then, in a second terminal:
    K2_HOST=127.0.0.1 python -m k2monitor status

The shapes follow Moonraker's documentation and the community notes on port 9999.
It is a stand-in, not proof of how any particular firmware behaves.
"""
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

JOB_SECONDS = 240          # the pretend print takes four minutes
START = time.time()


def progress():
    return min(1.0, (time.time() - START) / JOB_SECONDS)


def objects():
    t, p = time.time() - START, progress()
    done = p >= 1
    return {
        "webhooks": {"state": "ready", "state_message": "Printer is ready"},
        "print_stats": {"filename": "p10_multicolor_sign.gcode", "total_duration": t,
                        "print_duration": min(t, JOB_SECONDS), "filament_used": 6650 * p,
                        "state": "complete" if done else "printing", "message": "",
                        "info": {"total_layer": None, "current_layer": None}},
        "display_status": {"progress": p, "message": None},
        "virtual_sdcard": {"progress": p, "is_active": not done},
        "extruder": {"temperature": 220 + 0.6 * math.sin(t), "target": 0.0 if done else 220.0},
        "heater_bed": {"temperature": 50 + 0.2 * math.sin(t / 3), "target": 0.0 if done else 50.0},
        "temperature_sensor chamber_temp": {"temperature": 31.4 + 2 * p},
        "filament_switch_sensor filament_sensor": {"filament_detected": True, "enabled": True},
        "toolhead": {"position": [130, 130, 3 * p, 0], "homed_axes": "xyz"},
        "box": {}, "motor_control": {}}


def history():
    rows = [("p01_calibration_cube", "completed", 1020, 2650), ("p06_storage_tray", "completed",
            4300, 13100), ("p05_phone_stand", "cancelled", 900, 3100),
            ("p15_jar", "completed", 5200, 15800), ("p02_nameplate", "error", 300, 700)]
    out, t = [], START - 5 * 86400
    for i, (name, status, secs, mm) in enumerate(rows, 1):
        out.append({"job_id": f"{i:06X}", "exists": True, "filename": f"{name}.gcode",
                    "status": status, "start_time": t, "end_time": t + secs + 200,
                    "print_duration": secs, "total_duration": secs + 200, "filament_used": mm,
                    "metadata": {}})
        t += 86400
    return out


def boxs_info():
    slots = [("Creality", "PLA", "Hyper PLA", "#01E3A5F", 82, 2), ("Creality", "PLA", "Hyper PLA",
             "#0F97316", 64, 2), ("eSUN", "PLA", "PLA+", "#0FFFFFF", 100, 1), ("", "", "", "", 0, 0)]
    active = int(time.time() - START) // 40 % 3
    return {"boxsInfo": {"same_material": [], "materialBoxs": [
        {"id": 0, "state": 0, "type": 1, "materials": [{"id": 0, "vendor": "", "type": "",
         "color": "", "name": "", "percent": 100, "state": 1, "selected": 0, "rfid": "0"}]},
        {"id": 1, "state": 1, "type": 0, "temp": 27.0, "humidity": 34.0, "materials": [
            {"id": i, "vendor": v, "type": t, "name": n, "color": c, "percent": p, "state": s,
             "selected": int(i == active), "rfid": "01001", "minTemp": 190, "maxTemp": 240}
            for i, (v, t, n, c, p, s) in enumerate(slots)]}]}}


def printer_para():
    o, p = objects(), progress()
    return {"nozzleTemp": f"{o['extruder']['temperature']:.6f}", "bedTemp0": "50.100000",
            "targetNozzleTemp": 220, "targetBedTemp0": 50, "boxTemp": 31, "layer": int(17 * p),
            "TotalLayer": 17, "printFileName": "/gcodes/p10_multicolor_sign.gcode",
            "printLeftTime": int(JOB_SECONDS * (1 - p)), "printProgress": int(100 * p),
            "cfsConnect": 1, "model": "F021", "hostname": "K2-MOCK",
            "err": {"errcode": 0, "key": 0, "value": ""}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query, keep_blank_values=True)
        files = [{"path": f"{j['filename']}", "modified": j["start_time"], "size": 412345,
                  "permissions": "rw"} for j in history()]
        routes = {
            "/server/info": lambda: {"klippy_connected": True, "klippy_state": "ready",
                                     "components": ["file_manager", "history", "job_queue"],
                                     "failed_components": [], "warnings": [],
                                     "moonraker_version": "mock", "api_version_string": "1.5.0"},
            "/printer/info": lambda: {"state": "ready", "state_message": "Printer is ready",
                                      "hostname": "K2-MOCK", "software_version": "mock"},
            "/printer/objects/list": lambda: {"objects": list(objects())},
            "/printer/objects/query": lambda: {"eventtime": time.time(), "status": {
                k: v for k, v in objects().items() if k in q}},
            "/server/files/list": lambda: files,
            "/server/files/metadata": lambda: {
                "filename": q.get("filename", [""])[0], "size": 412345, "slicer": "mock",
                "estimated_time": 1020, "layer_height": 0.2, "object_height": 20.0,
                "filament_total": 2650.0, "filament_weight_total": 7.9},
            "/server/history/list": lambda: {"count": len(history()), "jobs": history()},
            "/server/history/totals": lambda: {"job_totals": {
                "total_jobs": len(history()), "total_print_time": 11720.0,
                "total_filament_used": 35350.0}},
            "/server/job_queue/status": lambda: {"queued_jobs": [], "queue_state": "ready"}}
        known = url.path in routes
        body = {"result": routes[url.path]()} if known else {
            "error": {"code": 404, "message": "Not Found"}}
        data = json.dumps(body).encode()
        self.send_response(200 if known else 404)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def ws_handler(ws):
    ws.send(json.dumps(printer_para()))
    for text in ws:
        try:
            m = json.loads(text)
        except ValueError:
            continue
        params = m.get("params", {})
        if m.get("method") != "get":
            ws.send(json.dumps({"mock": "refused: this stand-in is read-only"}))
        elif "boxsInfo" in params:
            ws.send(json.dumps(boxs_info()))
        elif "ReqPrinterPara" in params:
            ws.send(json.dumps(printer_para()))


def start(http_port=4408, ws_port=9999):
    """Start both servers in the background. Returns a function that stops them."""
    http = ThreadingHTTPServer(("127.0.0.1", http_port), Handler)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    ws = None
    try:
        from websockets.sync.server import serve
        ws = serve(ws_handler, "127.0.0.1", ws_port, subprotocols=["wsslicer"])
        threading.Thread(target=ws.serve_forever, daemon=True).start()
    except ImportError:
        print("websockets is not installed, so the pretend CFS channel is off")

    def stop():
        http.shutdown()
        http.server_close()
        if ws:
            ws.shutdown()
    return stop
