"""Lesson 14 - SQLite. A real database in one file, included with Python."""
import sqlite3

db = sqlite3.connect(":memory:")            # use a file name to keep the data
db.execute("CREATE TABLE print(name TEXT, material TEXT, grams REAL, ok INT)")
db.executemany("INSERT INTO print VALUES(?,?,?,?)", [       # ? keeps data and commands apart
    ("cube", "PLA", 3.6, 1), ("tray", "PLA", 43.4, 1), ("case", "TPU", 13.9, 0)])
for material, count, grams, success in db.execute(
        "SELECT material, COUNT(*), SUM(grams), AVG(ok) FROM print GROUP BY material"):
    print(f"{material:<5}{count} prints {grams:>6.1f} g  {success:.0%} succeeded")
