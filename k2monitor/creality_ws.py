"""Read-only client for Creality's own WebSocket on port 9999 (this is where CFS data lives).

Creality does not document this interface. The field names come from community notes
(github.com/DaviBe92/k2-websocket-re, github.com/3dg1luk43/ha_creality_ws) and can change
with any firmware update, so every field is treated as optional.
Only "get" messages for the names in READ_ONLY can be sent.
"""
import json
import time

READ_ONLY = ("boxsInfo", "ReqPrinterPara", "reqHistory", "reqGcodeFile")


def read(host, port=9999, ask=("ReqPrinterPara", "boxsInfo"), seconds=4.0):
    """Connect, ask, listen for a few seconds, and return everything received as one dict."""
    from websockets.sync.client import connect          # pip install websockets

    from .moonraker import PrinterError
    for name in ask:
        if name not in READ_ONLY:
            raise PermissionError(f"{name} is not on the read-only list")
    state = {}
    try:
        with connect(f"ws://{host}:{port}", open_timeout=seconds, close_timeout=1,
                     subprotocols=["wsslicer"], ping_interval=None,
                     max_size=16 * 2**20) as ws:
            for name in ask:
                ws.send(json.dumps({"method": "get", "params": {name: 1}}))
            end = time.monotonic() + seconds
            while (left := end - time.monotonic()) > 0:
                try:
                    text = ws.recv(timeout=left)
                except TimeoutError:
                    break
                try:
                    message = json.loads(text)
                except ValueError:
                    continue
                if not isinstance(message, dict):
                    continue
                if message.get("ModeCode") == "heart_beat":
                    ws.send("ok")
                    continue
                state.update(message)
                if "boxsInfo" in ask and "boxsInfo" in state and "nozzleTemp" in state:
                    break
    except Exception as e:                      # refused, timed out, closed, bad handshake
        if state:
            return state
        raise PrinterError(f"cannot read ws://{host}:{port}: {type(e).__name__}: {e}") from None
    return state


def tidy_color(raw):
    """'#0fa7c0c' -> '#FA7C0C'. The printer puts an extra 0 in front of the colour."""
    digits = str(raw or "").lstrip("#")
    return "#" + digits[-6:].upper() if len(digits) >= 6 else ""


def cfs_slots(state):
    """Turn boxsInfo into simple rows. Returns [] when the printer sent no CFS data."""
    rows = []
    for unit in (state.get("boxsInfo") or {}).get("materialBoxs") or []:
        external = unit.get("type") == 1
        for m in unit.get("materials") or []:
            number = m.get("id", 0)
            label = "spool holder" if external else f"{unit.get('id')}{'ABCD'[number % 4]}"
            loaded = m.get("state", 0) != 0 and bool(m.get("type"))
            rows.append({
                "slot": label, "loaded": loaded, "vendor": m.get("vendor") or "",
                "material": m.get("type") or "", "name": m.get("name") or "",
                "color": tidy_color(m.get("color")) if loaded else "",
                # Only RFID spools report a real estimate; others always say 100.
                "percent": m.get("percent") if m.get("state") == 2 else None,
                "in_use": bool(m.get("selected")), "rfid": m.get("state") == 2,
                "humidity": unit.get("humidity"), "box_temp": unit.get("temp")})
    return rows
