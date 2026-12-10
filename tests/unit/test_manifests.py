from pathlib import Path

from command_center.core.registry import load_all_divisions, load_division_manifest


EXPECTED = {
    "offensive","ctf","web","network","osint","forensics","crypto","reverse","binary",
    "malware_analysis","cloud","threat_intelligence","development","defense","privacy",
    "general_offensive","general_scanning"
}


def test_all_divisions_present_and_valid():
    repo = Path(__file__).resolve().parents[2]
    divisions = load_all_divisions(repo / "divisions")
    ids = {d.id for d in divisions}
    assert len(divisions) == 17
    assert ids == EXPECTED
    for d in divisions:
        assert d.name
        assert d.description
        assert d.risk_level in {"low","medium","high","critical"}
        assert isinstance(d.workspace_template, list) and len(d.workspace_template) >= 1
        assert isinstance(d.tool_registry, list) and len(d.tool_registry) >= 1
        assert isinstance(d.isolation_policy, dict)
        assert d.isolation_policy.get("requires_explicit_approval_for_host_access") is True
        assert d.isolation_policy.get("host_mounts") == []
        assert d.isolation_policy.get("secrets_mounts") == []
        for t in d.tool_registry:
            assert t.name and t.purpose and t.source and t.license and t.install_method and t.status


def test_each_manifest_file_loads():
    repo = Path(__file__).resolve().parents[2]
    for did in EXPECTED:
        m = load_division_manifest(repo / "divisions" / did / "division.yaml")
        assert m.id == did
