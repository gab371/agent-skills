#!/usr/bin/env python3
"""Create the project's .agents/models.json from this skill's template, if it does not exist yet.

Usage (from anywhere inside the repository under review):
  python3 <skill>/scripts/init_models.py [--project-dir DIR]

The created file belongs to the project: edit and commit it. It lives outside every skill folder, so
`npx skills update` never overwrites it. An existing file is never touched.
Prints one line: `exists: <path>` or `created: <path>`.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "models.template.json"


def project_root(explicit: str | None) -> pathlib.Path:
    if explicit:
        return pathlib.Path(explicit).resolve()
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
        ).stdout.strip()
        return pathlib.Path(out)
    except (OSError, subprocess.CalledProcessError):
        return pathlib.Path.cwd()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project-dir", help="repository root (default: git top level, else current directory)")
    args = parser.parse_args()

    if not TEMPLATE.is_file():
        print(f"error: template not found: {TEMPLATE}", file=sys.stderr)
        return 1

    target = project_root(args.project_dir) / ".agents" / "models.json"
    if target.exists():
        print(f"exists: {target}")
        return 0

    data = json.loads(TEMPLATE.read_text())
    data.pop("$generated", None)  # marker of the skill's copy, not meant for the project's own file
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"created: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
