"""A tiny plugin system, inspired by how OctoPrint and Moonraker are organised.

    K2_HOST=127.0.0.1 python tools/mini_events.py --minutes 1

The core only reads the printer and announces events. Everything useful is a plugin: any file
in tools/plugins with functions named on_<event>. A broken plugin cannot stop the others.
"""
import argparse
import importlib.util
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from k2monitor import status  # noqa: E402
from k2monitor.config import Config  # noqa: E402
from k2monitor.notify import changes  # noqa: E402


class Bus:
    """Plugins subscribe to an event name, the core publishes, neither knows the other."""

    def __init__(self):
        self.listeners = {}

    def subscribe(self, event, function):
        self.listeners.setdefault(event, []).append(function)

    def publish(self, event, **data):
        for function in self.listeners.get(event, []):
            try:
                function(**data)
            except Exception as e:                       # one bad plugin must not stop the rest
                print(f"plugin {function.__module__} failed on {event}: {e}")


def load_plugins(bus, folder=HERE / "plugins"):
    names = []
    for file in sorted(folder.glob("*.py")):
        spec = importlib.util.spec_from_file_location("plugin_" + file.stem, file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name in dir(module):
            if name.startswith("on_"):
                bus.subscribe(name[3:], getattr(module, name))
        names.append(file.stem)
    return names


def run(cfg, bus, minutes=None, read=status.collect):
    old, end = None, time.time() + minutes * 60 if minutes else None
    while end is None or time.time() < end:
        new = read(cfg)
        bus.publish("reading", status=new)
        for kind, text in changes(old, new):
            bus.publish(kind, text=text, status=new)
        old = new
        time.sleep(cfg.interval)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--minutes", type=float)
    a = ap.parse_args()
    main_bus = Bus()
    print("Plugins:", ", ".join(load_plugins(main_bus)))
    try:
        run(Config.load().require_host(), main_bus, a.minutes)
    except KeyboardInterrupt:
        pass
