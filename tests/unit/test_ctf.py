from pathlib import Path

from command_center.core.ctf import CTF_CATEGORIES, Challenge
from command_center.services.ctf_service import create_challenge_workspace, create_competition_workspace


def test_categories_present():
    assert "Web" in CTF_CATEGORIES
    assert "Reverse" in CTF_CATEGORIES
    assert "AI" not in CTF_CATEGORIES
    assert "Hardware" not in CTF_CATEGORIES
    assert len(CTF_CATEGORIES) == 9


def test_create_competition_workspace(tmp_path: Path):
    root = create_competition_workspace(tmp_path, "Test Cup 2026")
    assert (root / "Web").exists()
    assert (root / "Crypto").exists()
    assert (root / "Notes").exists()
    assert (root / ".waqar" / "competition.yaml").exists()
    assert not (root / "AI").exists()


def test_create_challenge_workspace(tmp_path: Path):
    create_competition_workspace(tmp_path, "Test Cup")
    ch = Challenge(competition="Test Cup", name="RSA Baby", category="Crypto", difficulty="easy")
    p = create_challenge_workspace(tmp_path, ch)
    assert (p / "challenge.yaml").exists()
    assert (p / "notes" / "NOTES.md").exists()
    assert (p / "artifacts").exists()
