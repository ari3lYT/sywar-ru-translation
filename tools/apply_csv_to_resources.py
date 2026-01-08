#!/usr/bin/env python3
import argparse
import csv
from collections import defaultdict
from pathlib import Path


def parse_strings(data: bytes):
    entries = []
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
        entries.append({"start": pos, "end": pos + 8 + length, "text": text})
        pos += 8 + length
    return entries


def apply_translations(data: bytes, entries, translations, force: bool):
    out = bytearray()
    last = 0
    for i, entry in enumerate(entries):
        out += data[last : entry["start"]]
        new_text = translations.get(i)
        if new_text is None or new_text == "":
            out += data[entry["start"] : entry["end"]]
        else:
            if not force and translations["_orig"].get(i) != entry["text"]:
                raise ValueError(
                    "original text mismatch at index {}".format(i)
                )
            new_bytes = new_text.encode("utf-8")
            out += b"\x05\x00\x00\x00"
            out += len(new_bytes).to_bytes(4, "little")
            out += new_bytes + b"\x00"
        last = entry["end"]
    out += data[last:]
    return bytes(out)


def main():
    parser = argparse.ArgumentParser(
        description="Apply translations from CSV to extracted files"
    )
    parser.add_argument("src_dir", type=Path, help="extracted directory")
    parser.add_argument("csv_path", type=Path, help="CSV with translations")
    parser.add_argument(
        "--force",
        action="store_true",
        help="ignore original-text mismatch",
    )
    parser.add_argument(
        "--match-text",
        action="store_true",
        help="match translations by original text, ignoring index",
    )
    args = parser.parse_args()

    per_file = defaultdict(dict)
    per_file_orig = defaultdict(dict)
    text_map = {}

    with args.csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            file_rel = row["file"]
            index = int(row["index"])
            per_file[file_rel][index] = row.get("translation", "")
            per_file_orig[file_rel][index] = row.get("original", "")
            orig = row.get("original", "")
            trans = row.get("translation", "")
            if orig and trans and orig not in text_map:
                text_map[orig] = trans

    for file_rel, translations in per_file.items():
        file_path = args.src_dir / file_rel
        if not file_path.exists():
            raise FileNotFoundError(file_path)
        data = file_path.read_bytes()
        entries = parse_strings(data)
        if args.match_text:
            translated = {}
            translated["_orig"] = {}
            for i, entry in enumerate(entries):
                if entry["text"] in text_map:
                    translated[i] = text_map[entry["text"]]
                    translated["_orig"][i] = entry["text"]
            new_data = apply_translations(data, entries, translated, True)
        else:
            translations["_orig"] = per_file_orig[file_rel]
            new_data = apply_translations(data, entries, translations, args.force)
        file_path.write_bytes(new_data)


if __name__ == "__main__":
    main()
