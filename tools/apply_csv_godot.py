#!/usr/bin/env python3
import argparse
import shutil
import subprocess
from pathlib import Path

DEFAULT_GODOT = Path("tools/godot_4.3/Godot_v4.3-stable_linux.x86_64")
SCRIPT_NAME = "apply_csv_godot.gd"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply CSV translations using Godot to avoid string length limits"
    )
    parser.add_argument("extracted_dir", type=Path, help="extracted directory")
    parser.add_argument("csv_path", type=Path, help="CSV with translations")
    parser.add_argument(
        "--godot",
        type=Path,
        default=DEFAULT_GODOT,
        help=f"Godot binary path (default: {DEFAULT_GODOT})",
    )
    args = parser.parse_args()

    extracted_dir = args.extracted_dir.resolve()
    csv_path = args.csv_path.resolve()
    godot = args.godot.resolve()

    if not extracted_dir.is_dir():
        print(f"error: extracted_dir not found: {extracted_dir}")
        return 1
    if not csv_path.is_file():
        print(f"error: csv not found: {csv_path}")
        return 1
    if not godot.is_file():
        print(f"error: godot binary not found: {godot}")
        return 1

    tools_dir = extracted_dir / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    src_script = Path(__file__).resolve().parent / SCRIPT_NAME
    dst_script = tools_dir / SCRIPT_NAME
    shutil.copy2(src_script, dst_script)
    rt_src = Path(__file__).resolve().parent / "translation_runtime.gd"
    rt_dst = extracted_dir / "scripts" / "translation_runtime.gd"
    rt_dst.parent.mkdir(parents=True, exist_ok=True)
    if rt_src.exists():
        shutil.copy2(rt_src, rt_dst)

    project_path = extracted_dir / "project.godot"
    project_backup = None
    if project_path.exists():
        project_backup = extracted_dir / "project.godot.bak"
        project_path.rename(project_backup)

    project_path.write_text(
        """config_version=5\n\n[application]\nconfig/name=\"SYWAR\"\n\n[autoload]\nAudioManager=\"*res://scripts/autoloads/audio_manager.gd\"\nGamemanager=\"*res://scripts/gamemanager.gd\"\nSaveManager=\"*res://scripts/save_manager.gd\"\n""",
        encoding="utf-8",
    )

    cmd = [
        str(godot),
        "--headless",
        "--path",
        str(extracted_dir),
        "--script",
        f"res://tools/{SCRIPT_NAME}",
        "--",
        "--csv",
        str(csv_path),
    ]

    try:
        subprocess.run(cmd, check=True)
    finally:
        dst_script.unlink(missing_ok=True)
        try:
            tools_dir.rmdir()
        except OSError:
            pass
        project_path.unlink(missing_ok=True)
        if project_backup and project_backup.exists():
            project_backup.rename(project_path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
