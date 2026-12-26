"""Find printers on your own home network by asking port 4408 of each address one question.

    python tools/find_printer.py                 checks the network this device is on
    python tools/find_printer.py 192.168.1.0/24

Use it only on a network that is yours. It refuses public addresses and large ranges.
"""
import argparse
import ipaddress
import json
import socket
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "termux_apps"))
from app03_network_checker import my_address  # noqa: E402


def ask(ip, port=4408):
    try:
        socket.create_connection((str(ip), port), 0.8).close()
    except OSError:
        return None
    try:
        with urllib.request.urlopen(f"http://{ip}:{port}/printer/info", timeout=3) as r:
            info = json.load(r)["result"]
            return f"{ip}  Moonraker/Klipper, name {info.get('hostname')}, {info.get('state')}"
    except (OSError, ValueError, KeyError):
        return f"{ip}  something else listens on port {port}"


def network(text):
    net = ipaddress.ip_network(text, strict=False)
    if not net.is_private or net.num_addresses > 1024:
        raise ValueError("only private networks with up to 1024 addresses")
    return net


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("network", nargs="?")
    a = ap.parse_args()
    try:
        net = network(a.network or my_address() + "/24")
    except ValueError as e:
        raise SystemExit(f"Cannot scan that: {e}") from None
    print("Checking", net)
    with ThreadPoolExecutor(64) as pool:
        found = [r for r in pool.map(ask, net.hosts()) if r]
    print("\n".join(found) or "Nothing found. Is the printer on, and on this network?")
