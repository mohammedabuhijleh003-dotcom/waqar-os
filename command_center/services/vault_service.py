from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class VaultEntry:
    name: str
    path: str
    purpose: str
    encrypted: str = "unknown"  # unknown/planned/yes/no
    notes: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class VaultIndex:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._save([])

    def _load(self) -> list[dict[str, Any]]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, items: list[dict[str, Any]]) -> None:
        self.path.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")

    def list(self) -> list[dict[str, Any]]:
        return self._load()

    def add(self, entry: VaultEntry) -> None:
        items = self._load()
        items = [i for i in items if not (i.get("name") == entry.name and i.get("path") == entry.path)]
        items.append(asdict(entry))
        self._save(items)

    def remove(self, name: str, path: str) -> bool:
        items = self._load()
        new = [i for i in items if not (i.get("name") == name and i.get("path") == path)]
        changed = len(new) != len(items)
        if changed:
            self._save(new)
        return changed
