# WAQAR OS — Master Architecture

## 1. Design constraints
- Target: Dell Vostro 3500 (i7-1165G7, 24GB, Iris Xe + MX330, 256GB SSD + 1TB HDD).
- Base: latest stable Fedora KDE Plasma. Preserve Fedora mechanisms.
- Enterprise scope, deep CTF, hybrid isolation, local+external AI.
- Safety: no destructive physical actions without separate explicit approval.

## 2. Layered architecture

| Layer | Components | Trust/privilege |
|---|---|---|
| L0 Fedora Base | KDE Plasma, DNF/RPM, systemd, SELinux, Firewalld, kernel | System-managed |
| L1 Platform Hardening | LUKS2 (planned), Btrfs (planned), SELinux Enforcing, firewalld zones, audit, backups | Admin, approval-gated |
| L2 Isolation | Podman rootless, KVM/QEMU/libvirt, Flatpak, isolated networks | User/rootless where possible |
| L3 Services | tool registry, CTF store, workspace manager, audit log, AI router, probes | Unprivileged; privileged broker separate |
| L4 WAQAR COMMAND | Qt6/PySide6 UI, module pages, policy confirmations | Unprivileged |
| L5 Divisions/Workflows | 16 division manifests + workspaces + docs | Mixed; isolated by default |
| L6 AI Core | local/external adapters, router, policy/redaction, audit | No root; no self-approval |

## 3. WAQAR COMMAND modules
System Overview, Security Center, Cyber Arsenal, CTF Operations, AI Core, Workspace Manager, Encrypted Vault, Network Status, Hardware Monitor, Storage Monitor, Gaming Center, Privacy Center, Application Manager, System Maintenance, Logs and Diagnostics, Backup and Recovery, Policy Manager, Audit Center, Integration Hub, Documentation Center.

## 4. Status truth model
Every reported status carries:
- state: VERIFIED | UNKNOWN | DEGRADED | NOT_INSTALLED | PLANNED
- source: probe/command/file/api
- checked_at: timestamp
- detail: human-readable evidence
- error: optional

Rule: no green/secure indicator without VERIFIED evidence.

## 5. Privileged action model
- UI collects intent -> policy engine evaluates -> user confirms -> privileged helper executes minimal command allowlist -> audit log records result.
- No arbitrary shell strings from UI/AI.
- Helper not implemented as active root component in this milestone.

## 6. CTF data model
Competition > Category > Challenge > (artifacts, notes, findings, flags, writeup, timeline).
Storage: local filesystem workspace + manifest/SQLite index (future). Flags redacted in UI/export by default.

## 7. AI data classes
PUBLIC, PROJECT_LOCAL, SENSITIVE, SECRET. SECRET never sent externally. External sends require explicit per-action approval and redaction.

## 8. Isolation policy
No default mounts of ~/.ssh, ~/.gnupg, browser profiles, password stores, /etc, host Docker socket, or personal files. VM malware analysis uses isolated network and no shared folders by default.
