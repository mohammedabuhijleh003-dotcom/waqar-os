# WAQAR OS — Master Implementation Plan

## Mission
Build a working, professional, security-first Fedora KDE Plasma cybersecurity workstation (WAQAR OS — CYBER WARDEN EDITION) with BLACK OPS desktop, WAQAR COMMAND, 16 divisions, Deep CTF Operations, WAQAR AI CORE, and hybrid isolation.

## Non-negotiables
- Fedora-based (no new distro). Preserve DNF/RPM/systemd/SELinux/Firewalld/KDE/update mechanisms.
- No destructive disk/boot/encryption actions without separate explicit approval per action.
- No secrets in Git. No fake security status. No root-by-default app.
- Windows-authored code is not Fedora proof.

## Milestones (safe-first)

### M0 — Governance & Skeleton (this workspace) — IN PROGRESS/DELIVERED
- Docs, decision log, safety model.
- Python package skeleton, schemas, domain models.
- Division manifests for all 16 divisions.
- CLI read-only status/report.
- Unit tests.
- **Exit criteria:** tests pass locally; no host changes.

### M1 — WAQAR COMMAND Foundation (Fedora target)
- PySide6 GUI shell, navigation, module pages.
- Read-only adapters: OS, systemd, firewalld, SELinux, disk usage (no partition changes), hardware, network.
- Audit log viewer (local).
- Packaging for Fedora (venv/RPM spec draft).
- **Requires:** Fedora KDE environment or VM; PySide6 install approval.

### M2 — Arsenal & Tool Registry
- Curated tool catalog with metadata (source/license/install method/risk).
- Status detection (installed/version) read-only.
- Install actions only behind explicit approval + trusted sources.

### M3 — Deep CTF Operations
- SQLite-backed local store.
- Competition/challenge CRUD, workspace generator (user-owned dirs), notes/writeup templates, flag registry with redaction.
- Export/import local-only.

### M4 — AI Core
- Provider/local runtime interfaces.
- Data classification/redaction policy engine.
- Task router and approval-gated execution.
- Audit log (metadata only).

### M5 — Hybrid Isolation
- Podman rootless environment templates.
- libvirt VM profile templates/manifests.
- No default host secret mounts.

### M6 — Desktop BLACK OPS
- KDE/Plasma theme package, icons, wallpaper, SDDM/lockscreen templates, terminal profile.
- Applied only after preview and approval.

### M7 — Security/Privacy Hardening & Deployment
- Fedora hardening checklist automation (approval-gated).
- Backup/recovery verification.
- Final install plan for physical laptop.

## Deployment phases (physical laptop)
A. Hardware audit (read-only) -> B. Backup/recovery verification -> C. Fedora Live test -> D. Final storage design -> E. Installation approval (explicit) -> F. Fedora install -> G. Initial config -> H. WAQAR OS deploy -> I. Testing -> J. Native continued development.

## Current blockers
- No access to target Dell laptop Fedora environment from this Windows workspace.
- No explicit approval for host inspection/install/storage actions.
- Git not installed in this environment (optional).
- PySide6/pytest may not be installed; project uses Python stdlib + PyYAML for core.
