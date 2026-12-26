"""App 5 - A print journal in SQLite: what you printed, with which settings, and how it went.

    python app05_print_log.py add "phone stand" PLA 47.7 --note "0.2 mm, great"
    python app05_print_log.py add "case" TPU 13.9 --failed --note "stringing, dry it"
    python app05_print_log.py list --find case
    python app05_print_log.py stats
"""
import argparse
import os
import sqlite3
from pathlib import Path

FILE = Path(os.environ.get("PRINT_LOG", Path.home() / "print-log.db"))


def connect(path=FILE):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS print(
        id INTEGER PRIMARY KEY, day TEXT DEFAULT (date('now', 'localtime')),
        name TEXT NOT NULL, material TEXT, grams REAL, ok INT, note TEXT)""")
    return db


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("name")
    p.add_argument("material")
    p.add_argument("grams", type=float)
    p.add_argument("--failed", action="store_true")
    p.add_argument("--note", default="")
    sub.add_parser("list").add_argument("--find", default="")
    sub.add_parser("stats")
    a = ap.parse_args()
    db = connect()
    if a.cmd == "add":
        with db:                                # commits, or undoes everything on an error
            db.execute("INSERT INTO print(name,material,grams,ok,note) VALUES(?,?,?,?,?)",
                       (a.name, a.material.upper(), a.grams, not a.failed, a.note))
        print("Saved.")
    elif a.cmd == "list":
        like = f"%{a.find}%"
        for r in db.execute("""SELECT id,day,ok,material,grams,name,note FROM print
                WHERE name LIKE ? OR note LIKE ? ORDER BY id DESC LIMIT 30""", (like, like)):
            print(f"{r[0]:>4} {r[1]} {'ok  ' if r[2] else 'FAIL'} {r[3]:<5}{r[4]:>6.1f} g  "
                  f"{r[5]}  {r[6]}")
    else:
        for r in db.execute("""SELECT material, COUNT(*), SUM(grams), 100.0*AVG(ok) FROM print
                GROUP BY material ORDER BY 3 DESC"""):
            print(f"{r[0]:<6}{r[1]:>4} prints {r[2]:>8.1f} g {r[3]:>5.0f} % succeeded")
    db.close()


if __name__ == "__main__":
    main()
