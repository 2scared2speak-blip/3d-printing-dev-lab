"""Connection settings, stored in one small JSON file outside the repository."""
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

HOME = Path(os.environ.get("K2_HOME", Path.home() / ".k2monitor"))
FILE = HOME / "config.json"
DATABASE = HOME / "k2.db"


@dataclass
class Config:
    host: str = ""
    # Port 4408 serves Fluidd and passes API calls on to Moonraker. On the K2 firmware
    # described by the community wiki, port 7125 only listens inside the printer itself.
    http_port: int = 4408
    ws_port: int = 9999
    interval: float = 5.0          # seconds between readings; values under 2 are raised to 2
    timeout: float = 4.0
    api_key: str = ""              # only if your Moonraker asks for one

    @classmethod
    def load(cls):
        data = {}
        if FILE.exists():
            data = json.loads(FILE.read_text(encoding="utf-8"))
        cfg = cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
        cfg.host = os.environ.get("K2_HOST", cfg.host)
        cfg.http_port = int(os.environ.get("K2_HTTP_PORT", cfg.http_port))
        cfg.ws_port = int(os.environ.get("K2_WS_PORT", cfg.ws_port))
        cfg.interval = max(2.0, float(cfg.interval))
        return cfg

    def save(self):
        HOME.mkdir(parents=True, exist_ok=True)
        FILE.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        return FILE

    def require_host(self):
        if not self.host:
            raise SystemExit("No printer address yet. Run:\n"
                             "  python -m k2monitor setup 192.168.1.50   (use your printer's IP)")
        return self
