from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from command_center.core.registry import load_all_divisions
from command_center.core.status import StatusItem, StatusState


@dataclass(slots=True)
class ToolStatus:
    name: str
    division: str
    status: StatusState
    detail: str
    source: str
    version: str | None = None


def _detect_version(command: str) -> str | None:
    """Read-only version detection. Never installs anything."""
    try:
        parts = command.split()
        if not parts:
            return None
        exe = shutil.which(parts[0])
        if not exe:
            return None
        proc = subprocess.run([exe, *parts[1:]], capture_output=True, text=True, timeout=5, check=False)
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0][:200] if out else None
    except Exception:
        return None


def scan_tools(repo_root: Path) -> list[ToolStatus]:
    divisions = load_all_divisions(repo_root / "divisions")
    results: list[ToolStatus] = []
    for div in divisions:
        for tool in div.tool_registry:
            # detection heuristic: use version_check command's first token
            cmd = (tool.version_check or "").strip()
            exe = cmd.split()[0] if cmd else tool.name
            found = shutil.which(exe)
            if found:
                version = _detect_version(cmd) if cmd else None
                results.append(ToolStatus(
                    name=tool.name, division=div.id, status=StatusState.VERIFIED,
                    detail=f"Found at {found}" + (f" | {version}" if version else ""),
                    source="shutil.which+version_check", version=version,
                ))
            else:
                results.append(ToolStatus(
                    name=tool.name, division=div.id, status=StatusState.NOT_INSTALLED,
                    detail=f"Not found in PATH (expected command: {exe}). Install only via approved trusted source.",
                    source="shutil.which",
                ))
    return results
