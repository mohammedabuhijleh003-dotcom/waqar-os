from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_CHECKLIST = [
    {"id": "inventory", "label": "Inventory important data and system state", "status": "pending"},
    {"id": "backup-created", "label": "Create backup of important data", "status": "pending"},
    {"id": "restore-tested", "label": "Restore test completed successfully", "status": "pending"},
    {"id": "luks-recovery-plan", "label": "LUKS recovery key/passphrase plan documented (no secrets in repo)", "status": "pending"},
    {"id": "fedora-media-verified", "label": "Fedora media checksum/signature verified", "status": "pending"},
    {"id": "hardware-audit", "label": "Read-only hardware audit completed", "status": "pending"},
    {"id": "final-approval", "label": "FINAL INSTALLATION APPROVAL REQUIRED reviewed and explicitly approved", "status": "pending"},
]


class BackupChecklistStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._save({"updated_at": datetime.now(timezone.utc).isoformat(), "items": DEFAULT_CHECKLIST})

    def _save(self, data: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def load(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def set_status(self, item_id: str, status: str, note: str = "") -> bool:
        data = self.load()
        found = False
        for item in data.get("items", []):
            if item.get("id") == item_id:
                item["status"] = status
                item["note"] = note
                item["updated_at"] = datetime.now(timezone.utc).isoformat()
                found = True
                break
        if found:
            data["updated_at"] = datetime.now(timezone.utc).isoformat()
            self._save(data)
        return found

    def summary(self) -> dict[str, Any]:
        data = self.load()
        items = data.get("items", [])
        total = len(items)
        done = sum(1 for i in items if i.get("status") == "done")
        return {"total": total, "done": done, "pending": total - done, "ready_for_install_review": total > 0 and done == total}
