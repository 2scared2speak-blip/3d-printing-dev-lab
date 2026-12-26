"""A read-only Moonraker client that uses only the standard library.

Only GET requests to the addresses in READ_ONLY can leave this class, so no bug elsewhere
in the program can start a print, move an axis or switch on a heater.
"""
import json
import urllib.error
import urllib.parse
import urllib.request

READ_ONLY = ("/server/info", "/printer/info", "/printer/objects/list", "/printer/objects/query",
             "/server/files/list", "/server/files/metadata", "/server/history/list",
             "/server/history/totals", "/server/job_queue/status", "/server/temperature_store",
             "/server/gcode_store", "/machine/system_info", "/machine/proc_stats")


class PrinterError(Exception):
    """Something went wrong, described in words a person can act on."""


class Moonraker:
    def __init__(self, host, port=4408, timeout=4.0, api_key=""):
        self.base = f"http://{host}:{port}"
        self.timeout, self.api_key = timeout, api_key

    def get(self, path, **params):
        if path not in READ_ONLY:
            raise PermissionError(f"{path} is not on the read-only list")
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["X-Api-Key"] = self.api_key
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                        timeout=self.timeout) as reply:
                body = reply.read()
        except urllib.error.HTTPError as e:
            hint = {401: "Moonraker wants a login or API key",
                    404: "this firmware does not offer that information",
                    503: "Klipper is not ready"}.get(e.code, "request refused")
            raise PrinterError(f"HTTP {e.code} for {path}: {hint}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            raise PrinterError(f"cannot reach {self.base}: {getattr(e, 'reason', e)}") from None
        try:
            data = json.loads(body)
        except ValueError:
            raise PrinterError(f"{url} answered, but not with JSON. Wrong port?") from None
        return data.get("result", data)

    def objects(self):
        return self.get("/printer/objects/list")["objects"]

    def query(self, names):
        """Read several printer objects in one request."""
        path = "/printer/objects/query"
        url_params = {n: "" for n in names}
        return self.get(path, **url_params)["status"]
