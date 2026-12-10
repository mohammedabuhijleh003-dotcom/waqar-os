from pathlib import Path

import pytest

from command_center.core.ctf import Challenge
from command_center.services.ctf_db import CTFStore


def test_ctf_db_persistence_and_filters(tmp_path: Path):
    db = CTFStore(tmp_path / "ctf.db")
    db.add_competition(type("C", (), {"name": "Cup", "event": "", "location": "local", "created_at": "2026-01-01T00:00:00Z"})())
    cid = db.add_challenge(Challenge(competition="Cup", name="RSA", category="Crypto", difficulty="easy"))
    assert cid > 0
    db.add_challenge(Challenge(competition="Cup", name="Web1", category="Web", difficulty="medium"))
    db.close()

    db2 = CTFStore(tmp_path / "ctf.db")
    all_ch = db2.list_challenges()
    assert len(all_ch) == 2
    crypto = db2.list_challenges(category="Crypto")
    assert len(crypto) == 1 and crypto[0]["name"] == "RSA"
    db2.update_status(cid, "solved")
    solved = db2.list_challenges(status="solved")
    assert len(solved) == 1
    stats = db2.stats()
    assert stats["challenges"] == 2
    assert stats["solved"] == 1
    assert stats["solved_pct"] == 50.0
    db2.close()


def test_ctf_db_notes_and_error_handling(tmp_path: Path):
    db = CTFStore(tmp_path / "ctf.db")
    cid = db.add_challenge(Challenge(competition="Cup2", name="Pwn1", category="Pwn"))
    nid = db.add_note(cid, "found offset 40")
    assert nid > 0
    notes = db.list_notes(cid)
    assert notes[0]["content"] == "found offset 40"

    with pytest.raises(ValueError):
        db.add_challenge(Challenge(competition="Cup2", name="Bad", category="Nope"))
    db.close()


def test_ctf_db_get_challenge(tmp_path: Path):
    db = CTFStore(tmp_path / "ctf.db")
    cid = db.add_challenge(Challenge(competition="Cup3", name="For1", category="Forensics"))
    ch = db.get_challenge(cid)
    assert ch is not None
    assert ch["name"] == "For1"
    assert db.get_challenge(99999) is None
    db.close()
