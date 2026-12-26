"""The monitor is tested against the pretend printer in k2monitor/mock.py."""
import json
import socket

import pytest
from k2monitor import config, creality_ws, mock, notify, status, store
from k2monitor.moonraker import Moonraker, PrinterError


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def cfg():
    c = config.Config(host="127.0.0.1", http_port=free_port(), ws_port=free_port(), timeout=3)
    stop = mock.start(c.http_port, c.ws_port)
    yield c
    stop()


@pytest.fixture
def db(tmp_path):
    connection = store.connect(tmp_path / "t.db")
    yield connection
    connection.close()


def test_status_merges_both_sources(cfg):
    s = status.collect(cfg)
    assert s["online"] and s["sources"] == ["moonraker", "creality"] and not s["problems"]
    assert s["state"] == "printing" and 215 < s["nozzle"] < 225 and s["layers"] == 17
    assert [c["slot"] for c in s["cfs"]] == ["spool holder", "1A", "1B", "1C", "1D"]


def test_cfs_values_are_cleaned(cfg):
    rows = creality_ws.cfs_slots(creality_ws.read(cfg.host, cfg.ws_port))
    assert rows[1]["color"] == "#1E3A5F" and rows[1]["percent"] == 82
    assert rows[3]["percent"] is None, "a spool without RFID has no real estimate"
    assert not rows[4]["loaded"]


def test_only_reading_is_possible(cfg):
    api = Moonraker(cfg.host, cfg.http_port)
    for path in ("/printer/print/start", "/printer/gcode/script", "/printer/emergency_stop"):
        with pytest.raises(PermissionError):
            api.get(path)
    with pytest.raises(PermissionError):
        creality_ws.read(cfg.host, cfg.ws_port, ask=("gcodeCmd",))


def test_offline_printer_is_reported_not_raised():
    s = status.collect(config.Config(host="127.0.0.1", http_port=free_port(), ws_port=free_port(),
                                     timeout=1))
    assert not s["online"] and len(s["problems"]) == 2


def test_missing_fields_do_not_crash():
    s = status.empty()
    status.from_moonraker(s, {})
    status.from_creality(s, {})
    assert s["nozzle"] is None and "not reported" in status.text(s)


def test_finish_and_loss_are_noticed():
    a, b = status.empty(), status.empty()
    a.update(online=True, state="printing", file="x.gcode")
    b.update(online=True, state="complete", file="x.gcode")
    assert notify.changes(a, b) == [("print_complete", "x.gcode finished")]
    assert notify.changes(b, status.empty())[0][0] == "connection_lost"
    assert notify.changes(None, a) == []


def test_inventory_separates_measured_from_estimated(db):
    n = store.add_spool(db, "Creality", "pla", "blue", 1000, 20, "1a")
    store.use(db, n, 100)
    assert store.spools(db)[0]["left_g"] == 900
    store.weigh(db, n, 850)
    row = store.spools(db)[0]
    assert row["left_g"] == 850 and row["slot"] == "1A" and row["quality"] == "includes estimates"
    with pytest.raises(ValueError):
        store.use(db, 99, 1)


def test_history_import_is_repeatable(db):
    store.import_history(db, mock.history())
    store.import_history(db, mock.history())
    r = store.report(db)
    assert r["jobs"] == 5 and r["by_status"]["completed"] == 3
    assert r["filament_g_estimate"] == pytest.approx(105, abs=2)


def test_filament_weight():
    assert store.grams(1000) == pytest.approx(2.98, abs=0.01)      # one metre of PLA


def test_dashboard_serves_page_and_json(cfg, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE", tmp_path / "d.db")
    from k2monitor.dashboard import create_app
    app = create_app(cfg, start_polling=False)
    app.config["poller"].latest = status.collect(cfg)
    web = app.test_client()
    assert b"K2 monitor" in web.get("/").data
    assert json.loads(web.get("/api/status").data)["status"]["online"]
    assert web.get("/api/history").json == []
    assert web.post("/api/status").status_code == 405


def test_upload_needs_the_word_send(cfg, tmp_path):
    from k2monitor.upload import upload
    f = tmp_path / "new.gcode"
    f.write_text("G28")
    assert upload(cfg, f, confirm=lambda _: "yes") is False
    with pytest.raises(PrinterError):                   # the stand-in refuses uploads
        upload(cfg, f, confirm=lambda _: "SEND")
    taken = tmp_path / "p15_jar.gcode"
    taken.write_text("G28")
    with pytest.raises(SystemExit):
        upload(cfg, taken, confirm=lambda _: "SEND")
