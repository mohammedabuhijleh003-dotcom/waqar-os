# Threat Model (Initial)

## Assets
- User data, CTF flags/notes/writeups, credentials/API keys, SSH keys, source code, system integrity, audit logs, VM images, backups.

## Threats and mitigations
| Threat | Risk | Mitigation |
|---|---|---|
| Accidental disk wipe/partition error | Critical | RED approval, no destructive commands, drive identity by model+serial/UUID, backup verification, dry-run plan |
| Malicious/untrusted tool or script | High | Trusted sources only, no curl|bash, dependency review, sandbox/VM isolation |
| Privilege escalation via WAQAR COMMAND | High | Unprivileged UI, allowlisted helper, no shell injection, polkit, audit |
| AI data exfiltration/prompt injection | High | Data classification, redaction, explicit external-send approval, no secrets, treat output as untrusted |
| Malware sample escape | High | Defensive-only, VM isolation, no host mounts, isolated network, snapshots |
| SELinux/firewalld weakening | Medium | Enforcing/active required, diagnose not disable |
| Supply-chain compromise | Medium | official repos, signature verification, pinned deps/SBOM later |
| Backup failure / lost LUKS key | High | recovery docs, keyslot planning, restore tests, no keys in git |
| SSD exhaustion | Medium | storage budgets, HDD for VMs/CTF, snapshot retention |
| NVIDIA/graphics instability | Medium | verify before install, Intel default, opt-in NVIDIA offload |

## Out of scope claims
No guarantee against zero-days, physical theft without strong passphrase+secure boot posture, or compromised upstream software.
