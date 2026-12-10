from __future__ import annotations

import argparse
import json
from pathlib import Path

from command_center.core.ctf import Challenge
from command_center.core.registry import load_all_divisions
from command_center.services.ai_store import AIConfigStore
from command_center.services.ctf_db import CTFStore
from command_center.services.ctf_service import create_challenge_workspace, create_competition_workspace
from command_center.services.system_probe import probe_basic_environment, summarize_states
from command_center.services.tool_registry import scan_tools


def cmd_status(_args: argparse.Namespace) -> int:
    items = probe_basic_environment()
    print(json.dumps({"summary": summarize_states(items), "items": [i.to_dict() for i in items],
                      "note": "Read-only local probe. UNKNOWN means not verified. No host changes performed."}, indent=2, ensure_ascii=False))
    return 0


def cmd_divisions(args: argparse.Namespace) -> int:
    base = Path(args.repo).resolve()
    divisions = load_all_divisions(base / "divisions")
    rows = [{"id": d.id, "name": d.name, "risk_level": d.risk_level, "tools": len(d.tool_registry), "workspace_dirs": len(d.workspace_template)} for d in divisions]
    print(json.dumps({"count": len(rows), "divisions": rows}, indent=2, ensure_ascii=False))
    return 0


def cmd_tools_scan(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    results = scan_tools(repo)
    found = [r for r in results if r.status.value == "VERIFIED"]
    missing = [r for r in results if r.status.value != "VERIFIED"]
    print(json.dumps({
        "total": len(results), "found": len(found), "not_found": len(missing),
        "found_tools": [{"name": r.name, "division": r.division, "detail": r.detail} for r in found],
        "missing_tools": [{"name": r.name, "division": r.division, "status": r.status.value} for r in missing],
        "note": "Read-only PATH detection only. No installation performed.",
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_ctf_init(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    comp = create_competition_workspace(root, args.competition)
    db = CTFStore(root / ".waqar" / "ctf.db")
    from command_center.core.ctf import Competition
    db.add_competition(Competition(name=args.competition))
    db.close()
    print(json.dumps({"created": str(comp), "competition": args.competition, "local_only": True, "db": str(root / ".waqar" / "ctf.db")}, indent=2))
    return 0


def cmd_ctf_add(args: argparse.Namespace) -> int:
    base = Path(args.root).resolve()
    challenge = Challenge(competition=args.competition, name=args.name, category=args.category, difficulty=args.difficulty, description=args.description)
    path = create_challenge_workspace(base, challenge)
    challenge.workspace_path = str(path)
    db = CTFStore(base / ".waqar" / "ctf.db")
    from datetime import datetime, timezone
    cid = db.add_challenge(challenge, datetime.now(timezone.utc).isoformat())
    db.close()
    print(json.dumps({"created": str(path), "challenge_id": cid, "challenge": challenge.to_dict()}, indent=2))
    return 0


def cmd_ctf_stats(args: argparse.Namespace) -> int:
    db = CTFStore(Path(args.root).resolve() / ".waqar" / "ctf.db")
    stats = db.stats()
    db.close()
    print(json.dumps(stats, indent=2))
    return 0


def cmd_ai_route(args: argparse.Namespace) -> int:
    store = AIConfigStore(Path(args.config).resolve())
    decision = store.route_preview(args.task, args.data_class, args.preferred)
    print(json.dumps(decision, indent=2, ensure_ascii=False))
    return 0


def cmd_ai_init(args: argparse.Namespace) -> int:
    store = AIConfigStore(Path(args.config).resolve())
    print(json.dumps({"config": str(Path(args.config).resolve()), "providers": store.load(), "note": "All providers disabled by default. No secrets stored."}, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="waqar-cli", description="WAQAR COMMAND safe CLI (no destructive actions)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status", help="Read-only local status report"); s.set_defaults(func=cmd_status)
    d = sub.add_parser("divisions", help="List division manifests"); d.add_argument("--repo", default="."); d.set_defaults(func=cmd_divisions)
    t = sub.add_parser("tools-scan", help="Read-only tool detection (no install)"); t.add_argument("--repo", default="."); t.set_defaults(func=cmd_tools_scan)

    c = sub.add_parser("ctf-init", help="Create local CTF competition workspace"); c.add_argument("--root", required=True); c.add_argument("--competition", required=True); c.set_defaults(func=cmd_ctf_init)
    a = sub.add_parser("ctf-add", help="Create local CTF challenge workspace"); a.add_argument("--root", required=True); a.add_argument("--competition", required=True); a.add_argument("--name", required=True); a.add_argument("--category", required=True); a.add_argument("--difficulty", default="unknown"); a.add_argument("--description", default=""); a.set_defaults(func=cmd_ctf_add)
    cs = sub.add_parser("ctf-stats", help="Show local CTF stats"); cs.add_argument("--root", required=True); cs.set_defaults(func=cmd_ctf_stats)

    ai = sub.add_parser("ai-init", help="Create/show local AI provider config (disabled by default)"); ai.add_argument("--config", required=True); ai.set_defaults(func=cmd_ai_init)
    ar = sub.add_parser("ai-route", help="Preview AI routing decision (no external call)"); ar.add_argument("--config", required=True); ar.add_argument("--task", required=True); ar.add_argument("--data-class", default="PUBLIC"); ar.add_argument("--preferred"); ar.set_defaults(func=cmd_ai_route)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
