#!/usr/bin/env python3
import argparse
import hashlib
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
        pos += 16  # offset + size (unused for source)
        pos += 16  # md5 (unused for source)
        entries.append({"path": path, "flags": flags, "path_len": path_len})
    return data, data[:0x60], entries, file_base


def pack(src_pck: Path, src_dir: Path, out_pck: Path):
    src_data, header, entries, file_base = parse_entries(src_pck)

    # Rebuild table with original path_len/flags.
    table = bytearray()
    for entry in entries:
        path = entry["path"].encode("utf-8")
        pad_len = entry["path_len"] - len(path)
        if pad_len < 0:
            raise ValueError(f"path too long for table: {entry['path']}")
        table += struct.pack("<II", entry["flags"], entry["path_len"])
        table += path + (b"\x00" * pad_len)
        table += b"\x00" * (8 + 8 + 16)

    rebuilt_file_base = 0x60 + len(table)
    if rebuilt_file_base != file_base:
        # Keep original alignment and update header if needed.
        file_base = rebuilt_file_base
        header = bytearray(header)
        header[24:28] = struct.pack("<I", file_base)

    buf = bytearray()
    buf += header
    buf += table
    if len(buf) < file_base:
        buf += b"\x00" * (file_base - len(buf))
    if len(buf) != file_base:
        raise ValueError("header/table size mismatch")

    file_data = bytearray()
    offsets = []
    current_offset = file_base

    for entry in entries:
        if not entry["path"].startswith("res://"):
            raise ValueError(f"unexpected path: {entry['path']}")
        rel = entry["path"][len("res://") :]
        data = (src_dir / rel).read_bytes()
        pad = (16 - (current_offset % 16)) % 16
        if pad:
            file_data += b"\x00" * pad
            current_offset += pad
        rel_offset = current_offset - file_base
        offsets.append((rel_offset, len(data), hashlib.md5(data).digest()))
        file_data += data
        current_offset += len(data)

    write_pos = 0x60
    for entry, (offset, size, md5) in zip(entries, offsets):
        write_pos += 8 + entry["path_len"]
        buf[write_pos : write_pos + 16] = struct.pack("<QQ", offset, size)
        write_pos += 16
        buf[write_pos : write_pos + 16] = md5
        write_pos += 16

    # Preserve any tail data (e.g. project.binary appended after pack data).
    src_max_end = 0
    pos = 0x60
    while pos + 8 <= file_base:
        flags, path_len = struct.unpack("<II", src_data[pos : pos + 8])
        pos += 8
        if pos + path_len + 32 > file_base:
            break
        pos += path_len
        offset, size = struct.unpack("<QQ", src_data[pos : pos + 16])
        pos += 16
        pos += 16
        end = file_base + offset + size
        if end > src_max_end:
            src_max_end = end
    tail = src_data[src_max_end:]

    out_pck.write_bytes(buf + file_data + tail)


def main():
    parser = argparse.ArgumentParser(description="Pack Godot .pck")
    parser.add_argument("src_pck", type=Path, help="original .pck")
    parser.add_argument("src_dir", type=Path, help="directory to pack")
    parser.add_argument("out_pck", type=Path, help="output .pck")
    args = parser.parse_args()
    pack(args.src_pck, args.src_dir, args.out_pck)


if __name__ == "__main__":
    main()
