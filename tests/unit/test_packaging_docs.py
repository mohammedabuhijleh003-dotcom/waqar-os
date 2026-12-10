from pathlib import Path


def test_packaging_and_key_docs_exist():
    repo = Path(__file__).resolve().parents[2]
    expected = [
        "README.md","LICENSE","CHANGELOG.md","pyproject.toml",
        "docs/MASTER_PLAN.md","docs/MASTER_ARCHITECTURE.md","docs/SECURITY_MODEL.md","docs/THREAT_MODEL.md","docs/MIGRATION.md","docs/DEPLOYMENT_RUNBOOK.md",
        "packaging/waqar-command.desktop","packaging/waqar-command.spec","packaging/systemd-user/waqar-command.service",
        "scripts/fedora_iso_helper.py","scripts/build_migration_package.py","scripts/safe_local_audit.sh",
        "desktop/konsole/BlackOps.profile","desktop/konsole/BlackOps.colorscheme","desktop/plasma/BlackOps.colors","desktop/wallpaper/blackops-placeholder.svg",
    ]
    for rel in expected:
        assert (repo / rel).exists(), rel
