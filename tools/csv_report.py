"""Summarise any CSV file, for example one exported by k2monitor.

    python tools/csv_report.py jobs.csv --group status --sum print_s
"""
import argparse
import csv
from collections import defaultdict


def summarise(rows, group, total):
    out = defaultdict(lambda: [0, 0.0, 0])
    for row in rows:
        cell = out[row.get(group) or "(empty)"]
        cell[0] += 1
        try:
            cell[1] += float(row[total])
        except (TypeError, ValueError):
            cell[2] += 1                    # count what could not be added, do not hide it
    return dict(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--group", required=True)
    ap.add_argument("--sum", required=True)
    a = ap.parse_args()
    with open(a.file, newline="", encoding="utf-8-sig") as f:       # -sig accepts Excel's CSV too
        reader = csv.DictReader(f)
        rows = list(reader)
    missing = {a.group, a.sum} - set(reader.fieldnames or [])
    if missing:
        raise SystemExit(f"No column {', '.join(missing)}. There is: {', '.join(reader.fieldnames or [])}")
    for name, (n, total, skipped) in sorted(summarise(rows, a.group, a.sum).items()):
        print(f"{name:<20}{n:>6} rows {total:>14,.1f}" + (f"  ({skipped} not a number)" if skipped else ""))
