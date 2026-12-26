"""Combine both data sources into one simple status dictionary."""
import time

from .creality_ws import cfs_slots, read
from .moonraker import Moonraker, PrinterError

WANTED = ["webhooks", "print_stats", "display_status", "virtual_sdcard", "extruder",
          "heater_bed", "temperature_sensor chamber_temp", "filament_switch_sensor filament_sensor",
          "toolhead"]


def _number(value, digits=1):
    try:
        return round(float(value), digits)
    except (TypeError, ValueError):
        return None


def empty():
    return {"time": time.time(), "online": False, "state": "offline", "message": "", "file": "",
            "progress": None, "elapsed_s": None, "remaining_s": None, "nozzle": None,
            "nozzle_target": None, "bed": None, "bed_target": None, "chamber": None,
            "layer": None, "layers": None, "filament_mm": None, "filament_present": None,
            "error": "", "cfs": [], "sources": [], "problems": []}


def from_moonraker(s, data):
    """Fill s from a /printer/objects/query reply. Missing objects simply stay None."""
    stats, sd = data.get("print_stats") or {}, data.get("virtual_sdcard") or {}
    nozzle, bed = data.get("extruder") or {}, data.get("heater_bed") or {}
    info = stats.get("info") or {}
    s["state"] = stats.get("state") or (data.get("webhooks") or {}).get("state") or "unknown"
    s["message"] = stats.get("message") or ""
    s["file"] = stats.get("filename") or ""
    if s["file"]:
        fraction = (data.get("display_status") or {}).get("progress") or sd.get("progress")
        s["progress"] = _number(100 * fraction) if fraction is not None else None
        s["elapsed_s"] = _number(stats.get("print_duration"), 0)
        s["filament_mm"] = _number(stats.get("filament_used"), 0)
    s["nozzle"], s["nozzle_target"] = _number(nozzle.get("temperature")), _number(nozzle.get("target"))
    s["bed"], s["bed_target"] = _number(bed.get("temperature")), _number(bed.get("target"))
    s["chamber"] = _number((data.get("temperature_sensor chamber_temp") or {}).get("temperature"))
    s["layer"], s["layers"] = info.get("current_layer"), info.get("total_layer")
    s["filament_present"] = (data.get("filament_switch_sensor filament_sensor") or {}).get(
        "filament_detected")
    if s["state"] == "error":
        s["error"] = s["message"] or "Klipper reported an error"
    # A simple projection. The slicer's own estimate is better early in a print.
    if s["state"] == "printing" and s["progress"] and s["progress"] >= 3 and s["elapsed_s"]:
        s["remaining_s"] = round(s["elapsed_s"] * (100 - s["progress"]) / s["progress"])


def from_creality(s, w):
    """Fill gaps from Creality's WebSocket: CFS slots, layers and time left."""
    s["cfs"] = cfs_slots(w)
    for key, field in (("nozzle", "nozzleTemp"), ("nozzle_target", "targetNozzleTemp"),
                       ("bed", "bedTemp0"), ("bed_target", "targetBedTemp0"),
                       ("chamber", "boxTemp"), ("progress", "printProgress")):
        if s[key] is None and field in w and (key != "progress" or w.get("printFileName")):
            s[key] = _number(w[field])
    if w.get("printFileName"):
        s["file"] = s["file"] or str(w["printFileName"]).rsplit("/", 1)[-1]
        if w.get("TotalLayer"):
            s["layer"], s["layers"] = w.get("layer"), w["TotalLayer"]
        if w.get("printLeftTime"):
            s["remaining_s"] = _number(w["printLeftTime"], 0)
    code = (w.get("err") or {}).get("errcode") if isinstance(w.get("err"), dict) else None
    if code:
        s["error"] = f"printer error code {code}"


def collect(cfg, cfs=True):
    """One complete reading. Never raises for network trouble; see 'problems' instead."""
    s = empty()
    try:
        api = Moonraker(cfg.host, cfg.http_port, cfg.timeout, cfg.api_key)
        from_moonraker(s, api.query(WANTED))
        s["online"] = True
        s["sources"].append("moonraker")
    except PrinterError as e:
        s["problems"].append(str(e))
    if cfs:
        try:
            from_creality(s, read(cfg.host, cfg.ws_port, seconds=cfg.timeout))
            if not s["online"]:
                s["online"], s["state"] = True, "unknown"
            s["sources"].append("creality")
        except PrinterError as e:
            s["problems"].append(str(e))
        except ImportError:
            s["problems"].append("CFS data needs: pip install websockets")
    return s


def clock(seconds):
    if seconds is None:
        return "-"
    m = int(seconds) // 60
    return f"{m // 60}h {m % 60:02d}m" if m >= 60 else f"{m}m"


def text(s):
    """A readable multi-line summary."""
    def temp(now, target):
        if now is None:
            return "not reported"
        return f"{now} C" + (f" (target {target:.0f})" if target else "")
    out = [f"State     {s['state']}" + (f" - {s['message']}" if s["message"] else "")]
    if s["file"]:
        out.append(f"File      {s['file']}")
        if s["progress"] is not None:
            filled = int(s["progress"] / 5)
            out.append(f"Progress  [{'#' * filled}{'.' * (20 - filled)}] {s['progress']:.0f}%")
        if s["layers"]:
            out.append(f"Layer     {s['layer']} of {s['layers']}")
        out.append(f"Time      {clock(s['elapsed_s'])} so far, about {clock(s['remaining_s'])} left")
        if s["filament_mm"]:
            out.append(f"Filament  {s['filament_mm'] / 1000:.2f} m used")
    out += [f"Nozzle    {temp(s['nozzle'], s['nozzle_target'])}",
            f"Bed       {temp(s['bed'], s['bed_target'])}",
            f"Chamber   {temp(s['chamber'], None)}"]
    if s["error"]:
        out.append(f"ERROR     {s['error']}")
    return "\n".join(out)
