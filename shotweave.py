"""Shotweave: offline shot continuity and timing reports. Python 3.9+."""
import argparse
import csv
import json
from pathlib import Path

FIELDS = "id scene beat seconds frame camera action sound start end refs note".split()


def timecode(n, fps):
    seconds, frame = divmod(n, fps)
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{h:02}:{m:02}:{s:02}:{frame:02}"


def analyze(project):
    if not isinstance(project, dict) or project.get("fps") not in (24, 25, 30):
        raise ValueError("fps must be 24, 25 or 30")
    fps = int(project["fps"])
    shots = project.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("missing shots")
    seen, rows, prev, cursor = set(), [], None, 0
    for i, shot in enumerate(shots, 1):
        if not isinstance(shot, dict):
            raise ValueError(f"Invalid shot {i}")
        row = {k: shot.get(k, "") for k in FIELDS}
        if any(not isinstance(v, str) for k, v in row.items() if k != "seconds"):
            raise ValueError(f"Invalid field in shot {i}")
        key = row["id"].strip()
        if not key or key in seen:
            raise ValueError(f"Missing or duplicate shot ID at {i}")
        seen.add(key)
        d = row["seconds"]
        if type(d) not in (float, int) or not 0 < d <= 86400 or abs(d*fps-round(d*fps)) > 1e-6:
            raise ValueError(f"Invalid frame duration at {key}")
        warnings = ["missing " + k for k in ("scene", "action", "start", "end") if not row[k].strip()]
        if prev and row["scene"].strip() and prev["scene"].strip() == row["scene"].strip():
            if row["start"].strip() and prev["end"].strip() and prev["end"].strip() != row["start"].strip():
                warnings.append(f"review {prev['id']} -> {key}")
        row["in"] = timecode(cursor, fps)
        cursor += round(d*fps)
        row["out"] = timecode(cursor, fps)
        row["review"] = " | ".join(warnings)
        rows.append(row)
        prev = row
    return rows


def safe(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    try:
        rows = analyze(json.loads(args.project.read_text(encoding="utf-8-sig")))
        if args.csv:
            with args.csv.open("x", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(rows[0].keys())
                writer.writerows([safe(v) for v in row.values()] for row in rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(rows)} shots | out {rows[-1]['out']}")
    for row in rows:
        if row["review"]:
            print(row["id"], row["review"])
    return int(any(row["review"] for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
