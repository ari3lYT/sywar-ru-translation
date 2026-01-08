#!/usr/bin/env python3
import argparse
import struct
from pathlib import Path


def parse_entries(pck_path: Path):
    data = pck_path.read_bytes()
    if data[:4] != b"GDPC":
        raise ValueError("not a GDPC PCK file")
    file_base = struct.unpack("<I", data[24:28])[0]

    pos = 0x60
    entries = []
    while pos + 8 <= file_base:
        flags, path_len = struct.unpack("<II", data[pos:pos + 8])
        pos += 8
        if pos + path_len + 32 > file_base:
            break
        raw_path = data[pos:pos + path_len]
        path = raw_path.split(b"\x00", 1)[0].decode("utf-8", "replace")
        pos += path_len
        offset, size = struct.unpack("<QQ", data[pos:pos + 16])
        pos += 16
        md5 = data[pos:pos + 16]
        pos += 16
        entries.append(
            {
                "path": path,
                "flags": flags,
                "path_len": path_len,
                "offset": offset,
                "size": size,
                "md5": md5,
            }
        )
    return data, entries, file_base


def unpack(pck_path: Path, out_dir: Path):
    data, entries, file_base = parse_entries(pck_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        path = entry["path"]
        if not path.startswith("res://"):
            continue
        rel = path[len("res://") :]
        dest = out_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        start = file_base + entry["offset"]
        end = start + entry["size"]
        dest.write_bytes(data[start:end])


def main():
    parser = argparse.ArgumentParser(description="Unpack Godot .pck")
    parser.add_argument("pck", type=Path, help="path to .pck")
    parser.add_argument("out_dir", type=Path, help="output directory")
    args = parser.parse_args()
    unpack(args.pck, args.out_dir)


if __name__ == "__main__":
    main()
