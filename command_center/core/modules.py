from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ModuleDef:
    key: str
    name: str
    description: str
    safety: str = "read-only"


MODULES: list[ModuleDef] = [
    ModuleDef("overview", "System Overview", "National cyber command overview, verified system status, and operational readiness."),
    ModuleDef("security", "Security Center", "Hardening, SELinux, firewall, access control, and protection status (verified only)."),
    ModuleDef("arsenal", "Cyber Arsenal", "Central registry of tools, versions, trusted sources, and install status."),
    ModuleDef("ctf", "CTF Operations", "Competitions, challenges, workspaces, notes, writeups, and flags."),
    ModuleDef("offensive_ops", "Offensive Operations", "General authorized penetration-testing operations, toolkits, and engagement workspaces."),
    ModuleDef("recon_scanning", "Recon & Scanning", "General scanning, enumeration, discovery, and assessment workflows."),
    ModuleDef("defense_ops", "Defense Operations", "Defensive monitoring, hardening, incident response, and threat detection workflows."),
    ModuleDef("workspace", "Workspace Manager", "Division workspaces, templates, and recent project paths."),
    ModuleDef("vault", "Encrypted Vault", "Metadata/index for encrypted storage locations (no secrets stored)."),
    ModuleDef("network", "Network Status", "Interfaces, DNS, firewall zone, and connectivity (read-only)."),
    ModuleDef("storage", "Storage Monitor", "Disk usage and mount visibility (no partition changes)."),
    ModuleDef("gaming", "Gaming Center", "Steam/Proton/GPU profile readiness and compatibility notes."),
    ModuleDef("privacy", "Privacy Center", "Telemetry, data handling, and privacy controls checklist."),
    ModuleDef("apps", "Application Manager", "Curated app catalog and Flatpak/RPM source policy."),
    ModuleDef("maintenance", "System Maintenance", "Update/cleanup checks (approval-gated actions)."),
    ModuleDef("logs", "Logs and Diagnostics", "App logs and system diagnostics views (read-only)."),
    ModuleDef("backup", "Backup and Recovery", "Backup plan status and recovery checklist (no destructive actions)."),
    ModuleDef("policy", "Policy Manager", "GREEN/YELLOW/RED action policy and approval rules."),
    ModuleDef("audit", "Audit Center", "Audit trail for sensitive actions and policy decisions."),
    ModuleDef("docs", "Documentation Center", "Project docs, runbooks, and known limitations."),
]


def get_modules() -> list[ModuleDef]:
    return list(MODULES)
