# Security Model

## Principles
Security by design, privacy by default, least privilege, defense in depth, transparency, recoverability.

## Permission classes
- **GREEN (autonomous, project-local):** docs/code/tests inside approved workspace, read-only analysis.
- **YELLOW (explicit approval):** host installs/removals/config/firewall/SELinux/services/boot/kernel/GPU/network/mounts/privileged commands/external data transmission/private data access.
- **RED (separate explicit approval per action):** format/delete/resize partitions, OS install/reinstall, delete Windows, bootloader/EFI changes, encrypt/decrypt physical drives, LUKS keyslot/header changes, destructive disk commands, overwrite backups, delete personal files, factory reset, unknown scripts as root.

## Controls
- SELinux Enforcing (never disabled to bypass errors).
- Firewalld active with minimal zones/services.
- LUKS2 for SSD/HDD (planned; requires approval).
- Btrfs subvolumes for OS (planned).
- Rootless Podman preferred; VMs for stronger isolation.
- No secrets in Git; secret references via approved secret manager/env injection.
- Audit logs for privileged actions and AI routing decisions.

## WAQAR COMMAND security
- Runs unprivileged.
- Typed adapters; no shell interpolation of untrusted input.
- Privileged operations via minimal allowlisted helper (future, approval-gated).
- Explicit confirmation for sensitive actions.
- No fake status.

## AI security
- No unrestricted root. No self-approval.
- Data classification and redaction.
- External provider sends require explicit approval.
- Prompts/tool outputs treated as untrusted input.

## Limitations
No absolute security. Isolation reduces risk, not eliminates it. MX330/driver/tooling vulnerabilities and user mistakes remain possible.
