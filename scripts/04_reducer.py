"""Hadoop Streaming reducer that sums mapper values for each key."""

import sys


def main() -> None:
    current_key = None
    current_total = 0

    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line or "\t" not in line:
            continue
        key, value = line.split("\t", 1)
        try:
            number = int(value)
        except ValueError:
            continue

        if current_key is not None and key != current_key:
            print(f"{current_key}\t{current_total}")
            current_total = 0

        current_key = key
        current_total += number

    if current_key is not None:
        print(f"{current_key}\t{current_total}")


if __name__ == "__main__":
    main()
