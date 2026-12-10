from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import yaml

from command_center.core.ctf import CTF_CATEGORIES, Challenge, Competition


def sanitize_name(name: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in ("-", "_", " ") else "_" for ch in name).strip()
    cleaned = "_".join(cleaned.split())
    return cleaned or "unnamed"


def competition_root(base: Path, competition_name: str) -> Path:
    return base / sanitize_name(competition_name)


def plan_competition_workspace(base: Path, competition_name: str) -> list[Path]:
    root = competition_root(base, competition_name)
    paths = [root]
    for cat in CTF_CATEGORIES:
        paths.append(root / cat)
    paths.extend([root / "Notes", root / "Writeups", root / "Reports", root / ".waqar"])
    return paths


def create_competition_workspace(base: Path, competition_name: str) -> Path:
    root = competition_root(base, competition_name)
    for path in plan_competition_workspace(base, competition_name):
        path.mkdir(parents=True, exist_ok=True)
    manifest = {
        "competition": asdict(Competition(name=competition_name)),
        "categories": CTF_CATEGORIES,
        "privacy": "local-only",
        "flag_redaction_default": True,
    }
    (root / ".waqar" / "competition.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
    return root


def create_challenge_workspace(base: Path, challenge: Challenge) -> Path:
    challenge.validate()
    comp = competition_root(base, challenge.competition)
    category_dir = comp / challenge.category
    chal_dir = category_dir / sanitize_name(challenge.name)
    for sub in ["notes", "artifacts", "scripts", "writeup"]:
        (chal_dir / sub).mkdir(parents=True, exist_ok=True)
    meta = challenge.to_dict()
    meta["workspace_path"] = str(chal_dir)
    (chal_dir / "challenge.yaml").write_text(yaml.safe_dump(meta, sort_keys=False), encoding="utf-8")
    # never create/store flag values automatically
    (chal_dir / "notes" / "NOTES.md").write_text(f"# {challenge.name}\n\n## Summary\n\n## Findings\n\n## Next steps\n", encoding="utf-8")
    return chal_dir
