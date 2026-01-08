# Godot PCK Tools

This folder contains helper scripts for unpacking, translating, and repacking
Godot `.pck` files.

## Scripts

- `unpack_pck.py`:
  - Extracts all files from a `.pck` into a directory.
- `pack_pck.py`:
  - Rebuilds a `.pck` from a directory, keeping the original file table layout.
- `strings_to_csv.py`:
  - Scans the extracted files and writes a CSV of all type=5 UTF-8 strings.
- `apply_csv_to_resources.py`:
  - Applies translations from the CSV back into the extracted files.
- `apply_csv_godot.py`:
  - Applies translations using Godot to rebuild `game.scn` so strings can grow.

## Typical Workflow

1) Unpack:
```
python3 tools/unpack_pck.py SYWAR.pck pck_extracted
```

2) Extract strings to CSV:
```
python3 tools/strings_to_csv.py pck_extracted strings.csv
```

3) Translate:
   - Fill `translation` column in `strings.csv`.

4) Apply translations (fast, in-place):
```
python3 tools/apply_csv_to_resources.py pck_extracted strings.csv
```
   - If you regenerated files from a clean extract and want to apply by text:
```
python3 tools/apply_csv_to_resources.py pck_extracted strings.csv --match-text
```

5) Apply translations (supports longer strings, recommended):
```
python3 tools/apply_csv_godot.py pck_extracted strings.csv
```

6) Pack:
```
python3 tools/pack_pck.py SYWAR.pck pck_extracted SYWAR_ru.pck
```

## Notes

- The CSV keeps a per-file `index` to avoid offset drift after edits.
- `apply_csv_to_resources.py` verifies that the original string still matches
  before replacing (can be overridden with `--force`).
- `apply_csv_godot.py` loads the exported scene and saves it back so string
  lengths can change safely (avoids truncated text).
- Some strings are resource paths or metadata; you can filter them by editing
  the CSV or using `--skip-paths` / `--min-len` on extraction.
- The packer preserves any tail data after the last file entry (Godot may
  append `project.binary` there in exported builds).
