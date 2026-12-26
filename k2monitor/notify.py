"""Notifications: Android through Termux:API, otherwise a line in the terminal."""
import shutil
import subprocess


def send(title, message):
    """Return the method used, so callers can tell the user what really happened."""
    tool = shutil.which("termux-notification")
    if tool:
        try:
            subprocess.run([tool, "--id", "k2monitor", "--title", title, "--content", message,
                            "--sound"], timeout=10, check=True)
            return "termux"
        except (subprocess.SubprocessError, OSError):
            pass                       # the Termux:API app is missing or not permitted
    print(f"\a*** {title}: {message}")
    return "terminal"


def changes(old, new):
    """Compare two readings and describe anything worth telling a person about."""
    if old is None:
        return []
    events, name = [], new["file"] or old["file"] or "print"
    was, now = old["state"], new["state"]
    if old["online"] and not new["online"]:
        events.append(("connection_lost", "Printer stopped answering"))
    if not old["online"] and new["online"]:
        events.append(("connection_back", "Printer is answering again"))
    if new["online"] and was != now:
        text = {"complete": f"{name} finished", "cancelled": f"{name} was cancelled",
                "error": f"{name} stopped with an error", "paused": f"{name} is paused",
                "printing": f"{name} started"}.get(now)
        if text and was in ("printing", "paused", "standby", "complete", "cancelled", "error"):
            events.append((f"print_{now}", text))
    if new["error"] and new["error"] != old["error"]:
        events.append(("printer_error", new["error"]))
    if old["filament_present"] and new["filament_present"] is False and now in ("printing", "paused"):
        events.append(("filament_out", "The filament sensor no longer sees filament"))
    active = [next((c["slot"] for c in s["cfs"] if c["in_use"]), None) for s in (old, new)]
    if all(active) and active[0] != active[1]:
        events.append(("filament_change", f"CFS changed from {active[0]} to {active[1]}"))
    return events
