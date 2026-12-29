"""Generate a blank, local-only profile audit for selected channels."""
from pathlib import Path
import argparse
import csv
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def create(alias, channels, destination):
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}', alias):
        raise ValueError("Use a simple non-identifying project alias")
    allowed = json.loads((ROOT / 'contract/handoff.schema.json').read_bytes())['properties']['targets']['items']['enum']
    targets = channels or allowed
    if len(set(targets)) != len(targets) or not set(targets) <= set(allowed):
        raise ValueError("Use distinct supported targets as listed in the channel index")
    with (ROOT / 'templates/profile.csv').open(encoding='utf-8', newline='') as f:
        template = list(csv.DictReader(f))
    if [row["check_id"] for row in template] != [f"P{i:02d}" for i in range(1, 15)]:
        raise ValueError("Incomplete audit template")
    if destination.suffix.lower() != ".csv":
        raise ValueError("Choose a new CSV file")
    with destination.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, list(template[0]), lineterminator="\n")
        writer.writeheader()
        for target in targets:
            for row in template:
                writer.writerow(dict(row, project_alias=alias, target=target, status="HOLD"))
    return len(targets) * len(template)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alias")
    parser.add_argument("destination", type=Path)
    parser.add_argument("--target", action="append")
    args = parser.parse_args()
    try:
        print(create(args.alias, args.target, args.destination), "unverified checks")
    except (ValueError, OSError) as error:
        sys.exit(str(error))
