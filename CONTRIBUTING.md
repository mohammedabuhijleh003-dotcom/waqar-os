# Contributing / Working Rules (WAQAR OS)

## Authority
- Project owner / final decision-maker: **WAQAR | وقار**.
- Work must follow the master directive and safety model.

## Non-negotiable safety rules
- Never format/delete/resize partitions, modify boot/EFI, encrypt/decrypt physical drives, delete Windows, or run destructive disk commands without **separate explicit approval** per action.
- Never execute unknown scripts as root. Never hide dangerous commands in scripts.
- Never store secrets, keys, tokens, personal data, or private CTF flags in Git.
- Never disable SELinux or Firewalld to bypass errors.
- Never claim a feature/security state is verified when it is not. Use UNKNOWN when unverified.

## Engineering rules
- Small, reviewable changes. Tests and docs with behavior changes.
- Prefer official Fedora/trusted sources for tools. No random binaries.
- WAQAR COMMAND runs unprivileged by default; privileged actions require explicit confirmation and a minimal audited mechanism.
- No fake placeholders presented as complete.

## Change workflow
1. Understand requirement and security impact.
2. Implement minimal correct change.
3. Run relevant tests/static checks.
4. Update docs/decision log when architecture/policy changes.
5. Report honestly: implemented/tested/blocked.
