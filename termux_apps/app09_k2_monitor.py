"""App 9 - A small K2 status screen for the terminal, in one file and without extra packages.

    python app09_k2_monitor.py 192.168.1.50
The full version with CFS data, history and notifications is the k2monitor package.
"""
import argparse
import json
import time
import urllib.parse
import urllib.request

OBJECTS = ("print_stats", "display_status", "extruder", "heater_bed",
           "temperature_sensor chamber_temp")


def read(host, port, timeout=4):
    query = "&".join(urllib.parse.quote(o) for o in OBJECTS)
    url = f"http://{host}:{port}/printer/objects/query?{query}"
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.load(r)["result"]["status"]


def screen(d):
    job, now = d.get("print_stats", {}), time.strftime("%H:%M:%S")
    done = (d.get("display_status", {}).get("progress") or 0) * 100
    lines = [f"K2  {now}  {job.get('state', 'unknown')}", job.get("filename") or "no file",
             f"[{'#' * int(done / 5):<20}] {done:.0f}%"]
    for title, key in (("Nozzle", "extruder"), ("Bed", "heater_bed"),
                       ("Chamber", "temperature_sensor chamber_temp")):
        t = d.get(key, {})
        value = t.get("temperature")
        lines.append(f"{title:<9}" + ("n/a" if value is None else f"{value:6.1f} C") + (
            f"  target {t['target']:.0f}" if t.get("target") else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("host")
    ap.add_argument("--port", type=int, default=4408)
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    wait = 5
    try:
        while True:
            try:
                text, wait = screen(read(a.host, a.port)), 5
            except (OSError, ValueError, KeyError) as e:
                wait = min(60, wait * 2)
                text = f"No reading: {e}\nTrying again in {wait} s"
            print(text if a.once else "\033[2J\033[H" + text, flush=True)
            if a.once:
                break
            time.sleep(wait)
    except KeyboardInterrupt:
        pass
