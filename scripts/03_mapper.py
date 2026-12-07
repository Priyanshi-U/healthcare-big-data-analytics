"""Hadoop Streaming mapper for healthcare summary counts.

The mapper reads CSV rows from standard input and emits key/value pairs.
Hadoop can send these pairs to reducers, while the same program can be tested
locally through a Windows command pipeline.
"""

import csv
import sys


def main() -> None:
    reader = csv.DictReader(sys.stdin)
    for row in reader:
        if not row.get("encounter_id"):
            continue

        for prefix, column in [
            ("age_group", "age_group"),
            ("gender", "gender"),
            ("readmission", "readmission_status"),
            ("diagnosis", "diag_1"),
        ]:
            value = (row.get(column) or "Unknown").strip()
            if value:
                print(f"{prefix}|{value}\t1")


if __name__ == "__main__":
    main()
