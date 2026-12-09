#!/usr/bin/env python3
"""统计业务 LOC：py + js + html + css，排除 vendor/README/Docker 等。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTS = {".py", ".js", ".html", ".css"}
SKIP_DIRS = {"node_modules", "__pycache__", ".venv", "vendor", ".git"}
SKIP_NAMES = {"README.md"}


def count_file(path: Path) -> int:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return 0
    return len(text.splitlines())


def iter_files() -> list[Path]:
    out: list[Path] = []
    for path in ROOT.rglob("*"):
        if path.name in SKIP_NAMES:
            continue
        if path.name == "Dockerfile" or path.name.startswith("docker-compose"):
            continue
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        if path.suffix.lower() in EXTS:
            out.append(path)
    return sorted(out)


def main() -> int:
    total = 0
    by_ext: dict[str, int] = {}
    for path in iter_files():
        n = count_file(path)
        total += n
        by_ext[path.suffix] = by_ext.get(path.suffix, 0) + n
    print(f"ROOT={ROOT}")
    print(f"BUSINESS_LOC_TOTAL={total}")
    for ext in sorted(by_ext):
        print(f"  {ext}: {by_ext[ext]}")
    print("GATE_3000=" + ("PASS" if total >= 3000 else "FAIL"))
    return 0 if total >= 3000 else 1


if __name__ == "__main__":
    sys.exit(main())