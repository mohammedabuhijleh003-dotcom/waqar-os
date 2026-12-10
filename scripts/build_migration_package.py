#!/usr/bin/env python3
"""Build a WAQAR OS migration package (local, no network, no disk/boot changes).

Creates:
- dist/waqar-os-migration-<timestamp>.zip
- dist/waqar-os-migration-<timestamp>.sha256
- dist/waqar-os-migration-<timestamp>.manifest.txt

Excludes: .venv, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, *.pyc, dist, .tmp-*, local runtime DBs.
"""

from __future__ import annotations

import argparse
import hashlib
import zipfile
from datetime import datetime, timezone
from pathlib import Path


EXCLUDE_DIRS = {".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "dist", ".git"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}


def should_include(path: Path, repo_root: Path) -> bool:
    rel = path.relative_to(repo_root)
    parts = set(rel.parts)
    if parts & EXCLUDE_DIRS:
        return False
    if any(part.startswith(".tmp") for part in rel.parts):
        return False
    if path.suffix in EXCLUDE_SUFFIXES:
        return False
    if ".waqar" in rel.parts:
        return False
    return True


def collect_files(repo_root: Path) -> list[Path]:
    files = [p for p in repo_root.rglob("*") if p.is_file() and should_include(p, repo_root)]
    return sorted(files)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build(repo_root: Path, out_dir: Path) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = f"waqar-os-migration-{ts}"
    zip_path = out_dir / f"{base}.zip"
    manifest_path = out_dir / f"{base}.manifest.txt"
    checksum_path = out_dir / f"{base}.sha256"

    files = collect_files(repo_root)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f"waqar-os/{f.relative_to(repo_root).as_posix()}")

    manifest_lines = [f"{f.relative_to(repo_root).as_posix()}\t{f.stat().st_size}" for f in files]
    manifest_path.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    digest = sha256_file(zip_path)
    checksum_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    return {"zip": str(zip_path), "manifest": str(manifest_path), "sha256": digest, "files": str(len(files))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", help="waqar-os repo root")
    ap.add_argument("--out", default="./dist", help="output dir inside repo")
    args = ap.parse_args(argv)
    result = build(Path(args.repo).resolve(), Path(args.out).resolve())
    for k, v in result.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
