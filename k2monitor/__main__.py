"""Command line: python -m k2monitor <command>"""
import argparse
import json
import socket
import time

from . import config, creality_ws, notify, status, store
from .moonraker import Moonraker, PrinterError

PORTS = [(80, "Creality web interface"), (4408, "Fluidd and the Moonraker API"),
         (4409, "Mainsail (only if you added it)"), (7125, "Moonraker directly"),
         (9999, "Creality's own channel (CFS data)"), (22, "SSH (only if root access is on)")]


def client(cfg):
    cfg.require_host()
    return Moonraker(cfg.host, cfg.http_port, cfg.timeout, cfg.api_key)


def port_open(host, port, timeout=2.0):
    try:
        with socket.create_connection((host, port), timeout):
            return "open"
    except ConnectionRefusedError:
        return "closed"
    except (TimeoutError, OSError):
        return "no answer"


def cmd_setup(cfg, a):
    cfg.host = a.host
    print(f"Saved {cfg.save()}")
    cmd_probe(cfg, a)


def cmd_probe(cfg, a):
    cfg.require_host()
    print(f"Testing {cfg.host} (connection tests only, nothing is changed)")
    for port, purpose in PORTS:
        print(f"  {port:<5} {port_open(cfg.host, port):<10} {purpose}")
    for port in dict.fromkeys((cfg.http_port, 4408, 7125, 80)):
        try:
            info = Moonraker(cfg.host, port, cfg.timeout, cfg.api_key).get("/server/info")
            print(f"Moonraker {info.get('moonraker_version')} answers on port {port}, "
                  f"Klipper is {info.get('klippy_state')}")
            if port != cfg.http_port:
                print(f"Tip: set \"http_port\": {port} in {config.FILE}")
            return
        except PrinterError:
            continue
    print("Moonraker did not answer on any known port.")


def cmd_info(cfg, a):
    api = client(cfg)
    print(json.dumps({"server": api.get("/server/info"), "printer": api.get("/printer/info")},
                     indent=2))


def cmd_objects(cfg, a):
    print("\n".join(sorted(client(cfg).objects())))


def cmd_status(cfg, a):
    cfg.require_host()
    s = status.collect(cfg)
    print(json.dumps(s, indent=2) if a.json else status.text(s))
    for p in s["problems"]:
        print("Note:", p)
    raise SystemExit(0 if s["online"] else 1)


def cmd_cfs(cfg, a):
    cfg.require_host()
    rows = creality_ws.cfs_slots(creality_ws.read(cfg.host, cfg.ws_port, seconds=cfg.timeout))
    if not rows:
        print("The printer answered but sent no CFS information.")
    for r in rows:
        left = f"{r['percent']}% (RFID estimate)" if r["percent"] is not None else "amount unknown"
        print(f"{'>' if r['in_use'] else ' '} {r['slot']:<13}" + (
            f"{r['material']:<6}{r['name']:<14}{r['color']:<9}{left}" if r["loaded"] else "empty"))
    humid = {r["humidity"] for r in rows if r["humidity"] is not None}
    if humid:
        print(f"CFS humidity: {', '.join(f'{h:.0f}%' for h in sorted(humid))}")


def cmd_watch(cfg, a):
    """Follow the printer, save readings, and send a notification when something happens."""
    cfg.require_host()
    db, old, wait = store.connect(), None, cfg.interval
    print(f"Watching {cfg.host} every {cfg.interval:.0f} s. Ctrl+C stops it.")
    end = time.time() + a.minutes * 60 if a.minutes else None
    try:
        while end is None or time.time() < end:
            s = status.collect(cfg)
            for kind, detail in notify.changes(old, s):
                store.log_event(db, kind, detail)
                notify.send("Creality K2", detail)
            store.log_reading(db, s)
            line = f"{time.strftime('%H:%M:%S')} {s['state']:<9}"
            if s["online"]:
                line += (f" {s['progress'] or 0:>4.0f}%  nozzle {s['nozzle']}  bed {s['bed']}"
                         f"  chamber {s['chamber']}")
                wait = cfg.interval
            else:
                wait = min(60, wait * 2)
                line += f" {s['problems'][0] if s['problems'] else ''} (retry in {wait:.0f} s)"
            print(line, flush=True)
            old = s
            time.sleep(wait)
    except KeyboardInterrupt:
        print("Stopped.")


def cmd_files(cfg, a):
    for f in sorted(client(cfg).get("/server/files/list"), key=lambda f: -f["modified"])[:a.limit]:
        print(f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(f['modified']))} "
              f"{f['size'] / 1e6:>7.1f} MB  {f['path']}")


def cmd_file(cfg, a):
    m = client(cfg).get("/server/files/metadata", filename=a.name)
    for key in ("filename", "slicer", "estimated_time", "layer_height", "object_height",
                "filament_total", "filament_weight_total", "filament_type"):
        if m.get(key) is not None:
            print(f"{key:<22} {status.clock(m[key]) if key == 'estimated_time' else m[key]}")


def cmd_queue(cfg, a):
    q = client(cfg).get("/server/job_queue/status")
    print(f"Queue is {q['queue_state']}, {len(q['queued_jobs'])} waiting")
    for j in q["queued_jobs"]:
        print(" ", j.get("filename"))


def cmd_history(cfg, a):
    db = store.connect()
    reply = client(cfg).get("/server/history/list", limit=a.limit, order="desc")
    store.import_history(db, reply["jobs"])
    for j in reply["jobs"]:
        print(f"{time.strftime('%Y-%m-%d', time.localtime(j['start_time']))} {j['status']:<12}"
              f"{status.clock(j.get('print_duration')):>8} "
              f"{store.grams(j.get('filament_used') or 0):>6.1f} g est.  {j['filename']}")


def cmd_report(cfg, a):
    db = store.connect()
    r = store.report(db, a.price, a.material, a.days)
    print(f"Jobs recorded        {r['jobs']}  " + ", ".join(f"{v} {k}" for k, v in
                                                           r["by_status"].items()))
    print(f"Printing time        {r['print_hours']} h")
    print(f"Filament (estimate)  {r['filament_g_estimate']} g, assuming everything was {a.material}")
    print(f"Cost (estimate)      {r['cost_estimate']} at {a.price} per kg")
    if r["utilisation_percent"] is not None:
        print(f"Utilisation          {r['utilisation_percent']} % of the time between the first "
              "and last job")


def cmd_health(cfg, a):
    db, since = store.connect(), time.time() - a.hours * 3600
    r = db.execute("""SELECT COUNT(*) n, SUM(online=0) off, MIN(nozzle) n0, MAX(nozzle) n1,
        MIN(bed) b0, MAX(bed) b1, MAX(chamber) c1 FROM reading WHERE time>?""", (since,)).fetchone()
    if not r["n"]:
        print("No readings yet. Leave 'python -m k2monitor watch' running for a while.")
        return
    print(f"{r['n']} readings in {a.hours:g} h, {r['off'] or 0} without an answer")
    print(f"Nozzle {r['n0']} to {r['n1']} C, bed {r['b0']} to {r['b1']} C, chamber up to {r['c1']} C")
    for e in db.execute("SELECT * FROM event WHERE time>? ORDER BY time DESC LIMIT 15", (since,)):
        print(f"  {time.strftime('%m-%d %H:%M', time.localtime(e['time']))} {e['kind']}: {e['detail']}")
    print("These are observations, not a diagnosis. See the troubleshooting chapter.")


def cmd_diagnose(cfg, a):
    """Write one text file with read-only facts that help when asking for support."""
    cfg.require_host()
    out = [f"K2 report {time.strftime('%Y-%m-%d %H:%M')}", ""]
    out += [f"port {p}: {port_open(cfg.host, p)}  ({why})" for p, why in PORTS]
    api = client(cfg)
    for path in ("/server/info", "/printer/info", "/printer/objects/list"):
        try:
            out += ["", f"== {path}", json.dumps(api.get(path), indent=1)]
        except PrinterError as e:
            out += ["", f"== {path}", f"not available: {e}"]
    out += ["", "== status", status.text(status.collect(cfg))]
    report = "\n".join(out).replace(cfg.host, "PRINTER_IP")
    with open(a.output, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"Wrote {a.output}. Your printer's address was removed. Read it before sharing it.")


def cmd_spool(cfg, a):
    db = store.connect()
    try:
        if a.action == "add":
            n = store.add_spool(db, a.maker, a.material, a.color, a.net, a.price, a.slot)
            print(f"Added spool {n}")
        elif a.action == "use":
            store.use(db, a.id, a.grams, "estimated", a.note)
        elif a.action == "weigh":
            store.weigh(db, a.id, a.left)
    except ValueError as e:
        raise SystemExit(str(e)) from None
    for s in store.spools(db):
        print(f"{s['id']:>3} {s['slot'] or '--':<4}{s['maker']:<12}{s['material']:<6}{s['color']:<12}"
              f"{s['left_g']:>6.0f} g of {s['net_g']:.0f}  ({s['quality']})")


def cmd_cost(cfg, a):
    weight = a.grams if a.grams else store.grams(a.meters * 1000, a.material)
    filament = weight / 1000 * a.price
    power = a.hours * a.watts / 1000 * a.kwh
    print(f"Filament {weight:.1f} g = {filament:.2f}\nPower    {a.hours} h at {a.watts:.0f} W = "
          f"{power:.2f}\nTotal    {filament + power:.2f} (estimate)")


def cmd_export(cfg, a):
    n = store.export_csv(store.connect(), a.table, a.output)
    print(f"Wrote {n} rows to {a.output}")


def cmd_dashboard(cfg, a):
    from .dashboard import run
    run(cfg.require_host(), "0.0.0.0" if a.lan else "127.0.0.1", a.port)


def cmd_upload(cfg, a):
    from .upload import upload
    upload(cfg.require_host(), a.file)


def cmd_mock(cfg, a):
    from . import mock
    stop = mock.start(cfg.http_port, cfg.ws_port)
    print(f"Pretend K2 on 127.0.0.1, ports {cfg.http_port} and {cfg.ws_port}. Ctrl+C stops it.")
    try:
        time.sleep(a.minutes * 60 if a.minutes else 10**8)
    except KeyboardInterrupt:
        pass
    stop()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="k2monitor", description="Watch a Creality K2. Read-only.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, func, help):
        p = sub.add_parser(name, help=help)
        p.set_defaults(func=func)
        return p
    add("setup", cmd_setup, "save the printer's IP address").add_argument("host")
    add("probe", cmd_probe, "test which services answer")
    add("info", cmd_info, "Moonraker and Klipper details")
    add("objects", cmd_objects, "list the data your firmware offers")
    add("status", cmd_status, "one reading").add_argument("--json", action="store_true")
    add("cfs", cmd_cfs, "filament slots")
    add("watch", cmd_watch, "follow, record and notify").add_argument("--minutes", type=float)
    add("files", cmd_files, "stored print files").add_argument("--limit", type=int, default=20)
    add("file", cmd_file, "details of one file").add_argument("name")
    add("queue", cmd_queue, "queued jobs")
    add("history", cmd_history, "past prints, copied to the local database").add_argument(
        "--limit", type=int, default=50)
    p = add("report", cmd_report, "totals from the local database")
    p.add_argument("--price", type=float, default=20.0, help="price per kg")
    p.add_argument("--material", default="PLA")
    p.add_argument("--days", type=float)
    add("health", cmd_health, "summary of saved readings").add_argument("--hours", type=float,
                                                                        default=24)
    add("diagnose", cmd_diagnose, "write a support report").add_argument(
        "--output", default="k2-report.txt")
    p = add("spool", cmd_spool, "filament inventory")
    s = p.add_subparsers(dest="action")
    q = s.add_parser("add")
    for name in ("maker", "material", "color"):
        q.add_argument(name)
    q.add_argument("--net", type=float, default=1000)
    q.add_argument("--price", type=float, default=0)
    q.add_argument("--slot", default="", help="for example 1A")
    q = s.add_parser("use")
    q.add_argument("id", type=int)
    q.add_argument("grams", type=float)
    q.add_argument("--note", default="")
    q = s.add_parser("weigh")
    q.add_argument("id", type=int)
    q.add_argument("left", type=float, help="grams of filament left")
    p = add("cost", cmd_cost, "estimate what a print costs")
    p.add_argument("--grams", type=float)
    p.add_argument("--meters", type=float, default=0)
    p.add_argument("--material", default="PLA")
    p.add_argument("--price", type=float, default=20)
    p.add_argument("--hours", type=float, default=0)
    p.add_argument("--watts", type=float, default=200, help="average draw; measure yours")
    p.add_argument("--kwh", type=float, default=0.17, help="price per kWh")
    p = add("export", cmd_export, "save a table as CSV")
    p.add_argument("table", choices=["reading", "event", "job", "spool", "usage"])
    p.add_argument("output")
    p = add("dashboard", cmd_dashboard, "web page for your phone")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--lan", action="store_true", help="let other devices at home open it")
    add("upload", cmd_upload, "store a sliced file on the printer (asks first)").add_argument("file")
    add("mock", cmd_mock, "run a pretend printer").add_argument("--minutes", type=float)
    a = ap.parse_args(argv)
    try:
        a.func(config.Config.load(), a)
    except PrinterError as e:
        raise SystemExit(f"Problem: {e}") from None


if __name__ == "__main__":
    main()
