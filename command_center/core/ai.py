from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class DataClass(str, Enum):
    PUBLIC = "PUBLIC"
    PROJECT_LOCAL = "PROJECT_LOCAL"
    SENSITIVE = "SENSITIVE"
    SECRET = "SECRET"  # never external


class ProviderKind(str, Enum):
    LOCAL = "local"
    EXTERNAL = "external"


@dataclass(slots=True)
class ProviderProfile:
    name: str
    kind: ProviderKind
    enabled: bool = False
    approved_for: list[DataClass] = field(default_factory=lambda: [DataClass.PUBLIC])
    supports: list[str] = field(default_factory=list)
    notes: str = ""

    def can_handle(self, data_class: DataClass) -> bool:
        if data_class == DataClass.SECRET:
            return False
        return self.enabled and data_class in self.approved_for


@dataclass(slots=True)
class RouteRequest:
    task_type: str
    data_class: DataClass
    needs_network: bool = False
    preferred_provider: str | None = None


@dataclass(slots=True)
class RouteDecision:
    provider: str | None
    reason: str
    allowed: bool
    requires_user_approval: bool = True
