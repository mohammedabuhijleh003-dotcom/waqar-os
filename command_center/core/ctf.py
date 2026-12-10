from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class ChallengeStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    SOLVED = "solved"
    BLOCKED = "blocked"
    ARCHIVED = "archived"


CTF_CATEGORIES = [
    "Web", "Crypto", "Forensics", "OSINT", "Pwn", "Reverse", "Misc",
    "Programming", "Network",
]


@dataclass(slots=True)
class Competition:
    name: str
    event: str = ""
    location: str = "local"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(slots=True)
class Challenge:
    competition: str
    name: str
    category: str
    difficulty: str = "unknown"
    description: str = ""
    status: ChallengeStatus = ChallengeStatus.OPEN
    workspace_path: str = ""
    tags: list[str] = field(default_factory=list)
    flag_redacted: bool = True

    def validate(self) -> None:
        if self.category not in CTF_CATEGORIES:
            raise ValueError(f"Unknown CTF category: {self.category}")
        if not self.name.strip():
            raise ValueError("Challenge name is required")
        if not self.competition.strip():
            raise ValueError("Competition name is required")

    def to_dict(self) -> dict[str, Any]:
        return {
            "competition": self.competition,
            "name": self.name,
            "category": self.category,
            "difficulty": self.difficulty,
            "description": self.description,
            "status": self.status.value,
            "workspace_path": self.workspace_path,
            "tags": self.tags,
            "flag_redacted": self.flag_redacted,
        }
