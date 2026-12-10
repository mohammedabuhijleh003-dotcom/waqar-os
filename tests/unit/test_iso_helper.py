from pathlib import Path

from scripts.fedora_iso_helper import parse_checksum_file, sha256_file


def test_parse_checksum_file():
    text = "SHA256 (Fedora-KDE-42-1.1.x86_64.iso) = " + "a" * 64 + "\n"
    assert parse_checksum_file(text, "Fedora-KDE-42-1.1.x86_64.iso") == "a" * 64
    assert parse_checksum_file(text, "missing.iso") is None


def test_sha256_file(tmp_path: Path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abc")
    h = sha256_file(p)
    assert len(h) == 64
    assert h == sha256_file(p)
