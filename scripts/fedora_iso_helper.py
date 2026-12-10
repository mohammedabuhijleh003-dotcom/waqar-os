#!/usr/bin/env python3
"""Fedora ISO download/checksum helper (reviewed, no auto-run).

This script DOES NOT claim verification success unless checksum comparison actually matches.
It does NOT install Fedora, does not modify disks/boot, and does not run privileged commands.

Typical usage (after reviewing URLs on official Fedora sources):
  python scripts/fedora_iso_helper.py --checksum-url <official-checksum-url> --iso-url <official-iso-url> --out ./downloads

You must verify the checksum file source is official and trusted. For strongest assurance, also verify GPG signature
of the CHECKSUM file using Fedora official signing keys (manual step documented in docs/DEPLOYMENT_RUNBOOK.md).
"""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path
from urllib.request import urlopen


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(url) as r, dest.open("wb") as f:  # noqa: S310 - URL provided explicitly by user
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)


def parse_checksum_file(text: str, iso_name: str) -> str | None:
    # supports lines like: SHA256 (Fedora-...iso) = <hex>
    for line in text.splitlines():
        if iso_name in line:
            m = re.search(r"([a-fA-F0-9]{64})", line)
            if m:
                return m.group(1).lower()
    return None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Fedora ISO checksum helper (no install, no disk changes)")
    p.add_argument("--checksum-url", required=True, help="Official Fedora CHECKSUM URL (review source!)")
    p.add_argument("--iso-url", required=True, help="Official Fedora ISO URL (review source!)")
    p.add_argument("--out", default="./downloads", help="Output directory")
    p.add_argument("--download", action="store_true", help="Actually download files (otherwise just prints plan)")
    args = p.parse_args(argv)

    out = Path(args.out)
    iso_name = args.iso_url.rstrip("/").split("/")[-1]
    checksum_name = args.checksum_url.rstrip("/").split("/")[-1]
    iso_path = out / iso_name
    checksum_path = out / checksum_name

    print("WAQAR OS Fedora ISO helper")
    print("NOTE: Verify URLs are official Fedora sources before use.")
    print(f"Checksum URL: {args.checksum_url}")
    print(f"ISO URL:      {args.iso_url}")
    print(f"Output dir:   {out.resolve()}")

    if not args.download:
        print("Dry-run only (no download). Re-run with --download after reviewing URLs.")
        return 0

    print(f"Downloading checksum: {checksum_name}")
    download(args.checksum_url, checksum_path)
    print(f"Downloading ISO: {iso_name} (this can be large)")
    download(args.iso_url, iso_path)

    checksum_text = checksum_path.read_text(encoding="utf-8", errors="ignore")
    expected = parse_checksum_file(checksum_text, iso_name)
    if not expected:
        print("ERROR: Could not find expected SHA256 for ISO in checksum file. NOT VERIFIED.")
        return 2

    actual = sha256_file(iso_path)
    print(f"Expected SHA256: {expected}")
    print(f"Actual SHA256:   {actual}")
    if actual.lower() == expected.lower():
        print("RESULT: CHECKSUM VERIFIED (SHA256 match).")
        print("IMPORTANT: Also verify CHECKSUM GPG signature using official Fedora keys for full authenticity.")
        return 0

    print("RESULT: CHECKSUM MISMATCH. NOT VERIFIED. Do not use this ISO.")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
