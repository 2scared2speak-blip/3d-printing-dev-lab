"""App 3 - Find out why something on your network does not answer.

    python app03_network_checker.py 192.168.1.50 --ports 80,4408,9999
"""
import argparse
import socket
import time


def check(host, port, timeout=2):
    """Return (state, milliseconds)."""
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout):
            state = "open"
    except ConnectionRefusedError:
        state = "refused (device is there, service is not)"
    except socket.gaierror:
        return "name not found", 0
    except (TimeoutError, OSError):
        state = "no answer (wrong IP, other network, or asleep)"
    return state, (time.perf_counter() - start) * 1000


def my_address():
    """The address this device uses on the local network. No data is sent."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))         # a reserved documentation address
            return s.getsockname()[0]
        except OSError:
            return "no network"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("host")
    ap.add_argument("--ports", default="80,4408,9999")
    a = ap.parse_args()
    print("This device:", my_address())
    for port in map(int, a.ports.split(",")):
        state, ms = check(a.host, port)
        print(f"{a.host}:{port:<6}{state}  {ms:.0f} ms")
