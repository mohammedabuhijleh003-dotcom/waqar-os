from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from command_center.core.audit import AuditEvent, AuditLogger


def get_audit_logger(repo_root: Path) -> AuditLogger:
    return AuditLogger(repo_root / ".waqar" / "audit.jsonl")


def read_audit_events(repo_root: Path, limit: int = 200) -> list[dict[str, Any]]:
    p = repo_root / ".waqar" / "audit.jsonl"
    if not p.exists():
        return []
    lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()[-limit:]
    events = []
    for line in lines:
        try:
            events.append(json.loads(line))
        except Exception:
            events.append({"raw": line})
    return events


def log_action(repo_root: Path, action: str, result: str, detail: dict[str, Any] | None = None) -> None:
    logger = get_audit_logger(repo_root)
    logger.log(AuditEvent(event_type="action", actor="local-user", action=action, result=result, detail=detail or {}))
