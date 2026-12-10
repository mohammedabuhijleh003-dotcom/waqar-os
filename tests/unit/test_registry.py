from pathlib import Path

from command_center.core.registry import load_all_divisions, load_division_manifest


def test_load_all_divisions():
    repo = Path(__file__).resolve().parents[2]
    divisions = load_all_divisions(repo / "divisions")
    assert len(divisions) == 17
    ids = {d.id for d in divisions}
    assert "ctf" in ids
    assert "malware_analysis" in ids


def test_division_manifest_has_tools():
    repo = Path(__file__).resolve().parents[2]
    ctf = load_division_manifest(repo / "divisions" / "ctf" / "division.yaml")
    assert ctf.name == "CTF Operations"
    assert len(ctf.tool_registry) >= 1
    assert ctf.risk_level in {"low", "medium", "high", "critical"}
