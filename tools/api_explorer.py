"""Explore your own printer's API, read-only: list what exists, look at one thing, follow changes.

    python tools/api_explorer.py list
    python tools/api_explorer.py show extruder "temperature_sensor chamber_temp"
    python tools/api_explorer.py follow extruder heater_bed      live changes, Ctrl+C stops
    python tools/api_explorer.py versions --save before.json     firmware and service versions
    python tools/api_explorer.py versions --compare before.json  what an update changed
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from k2monitor.config import Config  # noqa: E402
from k2monitor.moonraker import Moonraker, PrinterError  # noqa: E402


def versions(api):
    """Facts that change when firmware or services are updated."""
    server, printer = api.get("/server/info"), api.get("/printer/info")
    return {"moonraker": server.get("moonraker_version"), "api": server.get("api_version_string"),
            "klipper": printer.get("software_version"),
            "components": sorted(server.get("components", [])), "objects": sorted(api.objects())}


def difference(old, new):
    for key in new:
        if isinstance(new[key], list):
            gone, added = set(old.get(key, [])) - set(new[key]), set(new[key]) - set(old.get(key, []))
            yield from (f"{key}: removed {x}" for x in sorted(gone))
            yield from (f"{key}: added {x}" for x in sorted(added))
        elif old.get(key) != new[key]:
            yield f"{key}: {old.get(key)} -> {new[key]}"


def follow(cfg, names, limit=None):
    """Subscribe through Moonraker's WebSocket: the server sends changes, nobody has to poll."""
    from websockets.sync.client import connect
    request = {"jsonrpc": "2.0", "method": "printer.objects.subscribe", "id": 1,
               "params": {"objects": {n: None for n in names}}}
    with connect(f"ws://{cfg.host}:{cfg.http_port}/websocket", open_timeout=cfg.timeout) as ws:
        ws.send(json.dumps(request))
        for n, text in enumerate(ws):
            m = json.loads(text)
            if m.get("id") == 1:
                print(json.dumps(m.get("result", m.get("error")), indent=2))
            elif m.get("method") == "notify_status_update":
                print(json.dumps(m["params"][0]), flush=True)
            if limit and n >= limit:
                return


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("show").add_argument("names", nargs="+")
    sub.add_parser("follow").add_argument("names", nargs="+")
    v = sub.add_parser("versions")
    v.add_argument("--save", type=Path)
    v.add_argument("--compare", type=Path)
    a = ap.parse_args()
    cfg = Config.load().require_host()
    api = Moonraker(cfg.host, cfg.http_port, cfg.timeout, cfg.api_key)
    try:
        if a.cmd == "list":
            for name in sorted(api.objects()):
                print(name)
        elif a.cmd == "show":
            print(json.dumps(api.query(a.names), indent=2))
        elif a.cmd == "follow":
            follow(cfg, a.names)
        else:
            now = versions(api)
            if a.compare:
                changes = list(difference(json.loads(a.compare.read_text(encoding="utf-8")), now))
                print("\n".join(changes) or "Nothing changed.")
            else:
                print(json.dumps(now, indent=2))
            if a.save:
                a.save.write_text(json.dumps(now, indent=2), encoding="utf-8")
    except PrinterError as e:
        raise SystemExit(f"Problem: {e}") from None
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
