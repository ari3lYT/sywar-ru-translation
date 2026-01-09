#!/usr/bin/env python3
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Собрать переведенный SYWAR.pck из оригинального .pck и strings.csv"
    )
    parser.add_argument(
        "--pck",
        type=Path,
        required=True,
        help="путь к оригинальному SYWAR.pck",
    )
    parser.add_argument(
        "--godot",
        type=Path,
        required=True,
        help="путь к бинарнику Godot 4.3/4.4",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=REPO_ROOT / "strings.csv",
        help="путь к strings.csv (по умолчанию: ./strings.csv)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="куда сохранить SYWAR_ru.pck (по умолчанию рядом с входным .pck)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="перезаписать --out если уже существует",
    )
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="не удалять временную папку (для отладки)",
    )
    args = parser.parse_args()

    pck_path = args.pck.expanduser().resolve()
    csv_path = args.csv.expanduser().resolve()
    godot_path = args.godot.expanduser().resolve()
    out_path = (
        args.out.expanduser().resolve()
        if args.out is not None
        else pck_path.with_name("SYWAR_ru.pck")
    )

    if not pck_path.is_file():
        print(f"error: не найден .pck: {pck_path}", file=sys.stderr)
        return 1
    if not csv_path.is_file():
        print(f"error: не найден CSV: {csv_path}", file=sys.stderr)
        return 1
    if not godot_path.is_file():
        print(f"error: не найден Godot: {godot_path}", file=sys.stderr)
        return 1
    if out_path.exists() and not args.force:
        print(
            f"error: файл уже существует: {out_path} (добавьте --force)",
            file=sys.stderr,
        )
        return 1

    unpack_py = REPO_ROOT / "translator_tools" / "unpack_pck.py"
    apply_py = REPO_ROOT / "translator_tools" / "apply_csv_godot.py"
    pack_py = REPO_ROOT / "translator_tools" / "pack_pck.py"

    for tool in (unpack_py, apply_py, pack_py):
        if not tool.is_file():
            print(f"error: не найден скрипт: {tool}", file=sys.stderr)
            return 1

    temp_dir = Path(tempfile.mkdtemp(prefix="sywar_ru_build_"))
    extracted_dir = temp_dir / "pck_extracted"

    try:
        print("1/3 Распаковка .pck…")
        run([sys.executable, str(unpack_py), str(pck_path), str(extracted_dir)])

        print("2/3 Применение перевода через Godot…")
        run(
            [
                sys.executable,
                str(apply_py),
                str(extracted_dir),
                str(csv_path),
                "--godot",
                str(godot_path),
            ]
        )

        print("3/3 Сборка переведенного .pck…")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        run([sys.executable, str(pack_py), str(pck_path), str(extracted_dir), str(out_path)])

        print(f"Готово: {out_path}")
        return 0
    finally:
        if args.keep_temp:
            print(f"Временная папка оставлена: {temp_dir}")
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())

