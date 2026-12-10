from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class StatusState(str, Enum):
    VERIFIED = "VERIFIED"
    UNKNOWN = "UNKNOWN"
    DEGRADED = "DEGRADED"
    NOT_INSTALLED = "NOT_INSTALLED"
    PLANNED = "PLANNED"


@dataclass(slots=True)
class StatusItem:
    name: str
    state: StatusState
    detail: str
    source: str
    checked_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    evidence: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "state": self.state.value,
            "detail": self.detail,
            "source": self.source,
            "checked_at": self.checked_at,
            "evidence": self.evidence,
            "error": self.error,
        }

    @property
    def is_verified(self) -> bool:
        return self.state == StatusState.VERIFIED


def unknown(name: str, detail: str, source: str, error: str | None = None) -> StatusItem:
    return StatusItem(name=name, state=StatusState.UNKNOWN, detail=detail, source=source, error=error)


def planned(name: str, detail: str, source: str = "plan") -> StatusItem:
    return StatusItem(name=name, state=StatusState.PLANNED, detail=detail, source=source)
