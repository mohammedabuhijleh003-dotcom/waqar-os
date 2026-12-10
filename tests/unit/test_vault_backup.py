from pathlib import Path

from command_center.services.vault_service import VaultEntry, VaultIndex
from command_center.services.backup_service import BackupChecklistStore


def test_vault_index_persistence(tmp_path: Path):
    p = tmp_path / "vault.json"
    vi = VaultIndex(p)
    vi.add(VaultEntry(name="main", path="/data/vault", purpose="ctf", encrypted="planned"))
    vi2 = VaultIndex(p)
    items = vi2.list()
    assert len(items) == 1
    assert items[0]["name"] == "main"
    assert vi2.remove("main", "/data/vault") is True
    assert vi2.list() == []


def test_backup_checklist(tmp_path: Path):
    store = BackupChecklistStore(tmp_path / "backup.json")
    s = store.summary()
    assert s["total"] >= 5
    assert s["done"] == 0
    assert store.set_status("inventory", "done", "ok") is True
    s2 = store.summary()
    assert s2["done"] == 1
    assert store.set_status("nope", "done") is False
