#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path


def looks_like_path(s: str) -> bool:
    return s.startswith("res://") or s.startswith("uid://")


def extract_strings(data: bytes, min_len: int):
    results = []
    pos = 0
    size = len(data)
    while pos + 8 <= size:
        if data[pos : pos + 4] != b"\x05\x00\x00\x00":
            pos += 1
            continue
        length = int.from_bytes(data[pos + 4 : pos + 8], "little")
        if length < 1 or pos + 8 + length > size:
            pos += 1
            continue
        if data[pos + 8 + length - 1 : pos + 8 + length] != b"\x00":
            pos += 1
            continue
        raw = data[pos + 8 : pos + 8 + length - 1]
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            pos += 1
            continue
        if len(text) < min_len:
            pos += 8 + length
            continue
        results.append((pos, length, text))
        pos += 8 + length
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Extract type=5 UTF-8 strings into CSV"
    )
    parser.add_argument("src_dir", type=Path, help="extracted directory")
    parser.add_argument("csv_path", type=Path, help="output CSV path")
    parser.add_argument("--min-len", type=int, default=1, help="min length")
    parser.add_argument(
        "--skip-paths",
        action="store_true",
        help="skip res:// and uid:// strings",
    )
    args = parser.parse_args()

    rows = []
    for path in sorted(args.src_dir.rglob("*")):
        if not path.is_file():
            continue
        data = path.read_bytes()
        strings = extract_strings(data, args.min_len)
        index = 0
        for offset, length, text in strings:
            if args.skip_paths and looks_like_path(text):
                continue
            rows.append(
                {
                    "file": str(path.relative_to(args.src_dir)),
                    "index": index,
                    "offset": offset,
                    "length": length,
                    "original": text,
                    "translation": "",
                }
            )
            index += 1

    with args.csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "file",
                "index",
                "offset",
                "length",
                "original",
                "translation",
            ],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


if __name__ == "__main__":
    main()
