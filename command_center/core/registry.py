from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


REQUIRED_DIVISION_KEYS = {
    "id", "name", "description", "risk_level", "workspace_template", "tool_registry", "isolation_policy", "docs"
}
REQUIRED_TOOL_KEYS = {"name", "purpose", "source", "license", "install_method", "status"}


@dataclass(slots=True)
class ToolEntry:
    name: str
    purpose: str
    source: str
    license: str
    install_method: str
    status: str = "PLANNED"  # PLANNED/AVAILABLE/INSTALLED/UNAVAILABLE
    version_check: str | None = None
    isolation: str = "review-required"
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ToolEntry":
        missing = REQUIRED_TOOL_KEYS - set(data)
        if missing:
            raise ValueError(f"Tool entry missing keys: {sorted(missing)}")
        return cls(
            name=str(data["name"]),
            purpose=str(data["purpose"]),
            source=str(data["source"]),
            license=str(data["license"]),
            install_method=str(data["install_method"]),
            status=str(data.get("status", "PLANNED")),
            version_check=data.get("version_check"),
            isolation=str(data.get("isolation", "review-required")),
            notes=str(data.get("notes", "")),
        )


@dataclass(slots=True)
class DivisionManifest:
    id: str
    name: str
    description: str
    risk_level: str
    workspace_template: list[str]
    tool_registry: list[ToolEntry]
    isolation_policy: dict[str, Any]
    docs: list[str]
    quick_launch: list[dict[str, str]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DivisionManifest":
        missing = REQUIRED_DIVISION_KEYS - set(data)
        if missing:
            raise ValueError(f"Division manifest missing keys: {sorted(missing)}")
        tools = [ToolEntry.from_dict(t) for t in data.get("tool_registry", [])]
        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            description=str(data["description"]),
            risk_level=str(data["risk_level"]),
            workspace_template=[str(x) for x in data.get("workspace_template", [])],
            tool_registry=tools,
            isolation_policy=dict(data.get("isolation_policy", {})),
            docs=[str(x) for x in data.get("docs", [])],
            quick_launch=[dict(x) for x in data.get("quick_launch", [])],
        )


def load_division_manifest(path: Path) -> DivisionManifest:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Manifest must be a mapping: {path}")
    return DivisionManifest.from_dict(data)


def load_all_divisions(divisions_dir: Path) -> list[DivisionManifest]:
    manifests: list[DivisionManifest] = []
    for path in sorted(divisions_dir.glob("*/division.yaml")):
        manifests.append(load_division_manifest(path))
    return manifests
