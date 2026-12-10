from __future__ import annotations

from pathlib import Path

from command_center.core.registry import load_all_divisions


def plan_division_workspaces(base: Path, division_id: str, repo_root: Path) -> list[Path]:
    divisions = {d.id: d for d in load_all_divisions(repo_root / "divisions")}
    if division_id not in divisions:
        raise ValueError(f"Unknown division: {division_id}")
    div = divisions[division_id]
    root = base / div.id
    return [root] + [root / p for p in div.workspace_template]


def create_division_workspace(base: Path, division_id: str, repo_root: Path) -> Path:
    paths = plan_division_workspaces(base, division_id, repo_root)
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)
    return paths[0]
