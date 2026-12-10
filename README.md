# WAQAR OS — CYBER WARDEN EDITION

**System identity:** CYBER WARDEN  
**Desktop codename:** BLACK OPS  
**Central control application:** WAQAR COMMAND  
**Project owner:** WAQAR | وقار  
**Foundation (target):** Latest stable Fedora KDE Plasma (verify current stable release before version-specific deployment)

## What this is

WAQAR OS is a deeply customized, security-first Fedora KDE Plasma cybersecurity workstation project. It is **not** a new Linux distribution and must preserve Fedora's core architecture (DNF/RPM, systemd, SELinux, Firewalld, KDE Plasma, supported update mechanisms).

This repository contains project source code, documentation, safe configuration templates, tests, and deployment planning artifacts for:

- **BLACK OPS** desktop identity (professional dark operations aesthetic)
- **WAQAR COMMAND** (Qt6/PySide6 modular control center)
- **16 cybersecurity divisions** with tool registries, workspaces, and isolation policies
- **Deep CTF Operations** management
- **WAQAR AI CORE** (local + external providers, permission-gated)
- **Hybrid isolation** (rootless Podman, KVM/QEMU/libvirt, Flatpak sandboxing)

## Safety & truth model

- No destructive host/storage actions are performed by project code by default.
- WAQAR COMMAND must run unprivileged by default.
- Statuses are only reported as VERIFIED, UNKNOWN, DEGRADED, NOT_INSTALLED, or PLANNED based on real checks.
- No fake "secure" indicators. No hidden telemetry. No secrets in Git.
- Silence/general "continue" is never approval for sensitive or destructive actions.

## Current state (honest)

- **Implemented (workspace-local):** governance docs, architecture/security/threat/CTF/AI/storage/deployment planning docs, Python package skeleton for WAQAR COMMAND, core domain models (status/registry/policy/CTF/AI), division manifests/schemas, safe CLI/read-only probes scaffolding, unit tests.
- **Partially implemented:** WAQAR COMMAND UI shell (code skeleton; GUI execution requires PySide6 on target Fedora), module wiring, Fedora-native adapters.
- **Not executed / not changed:** no Fedora installation, no disk partitioning/encryption, no bootloader changes, no host package installs, no system configuration changes, no personal data access.
- **Blocked by approval/environment:** physical hardware audit on target laptop, backup verification, Fedora Live testing, any storage/boot changes, privileged host integration.

## Repository layout

See docs/MASTER_ARCHITECTURE.md and docs/MASTER_PLAN.md.

## Development (project-local, safe)

This repo is being authored in a Windows workspace for planning/code authoring. **Windows tests do not prove Fedora compatibility.** Final validation must run on Fedora KDE.

`powershell
python -m pytest -q
python -m command_center.app.cli status
`

If dependencies are missing, install only with explicit approval (project-local venv preferred).

## Deployment

See docs/DEPLOYMENT_READINESS.md and docs/INSTALLATION.md. **No physical disk/boot action is authorized without separate explicit approval.**

## License

LICENSE is currently proprietary/all-rights-reserved until the owner selects a license.
