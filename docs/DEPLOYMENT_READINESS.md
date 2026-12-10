# Deployment Readiness Checklist (WAQAR OS)

## Environment (current)
- [x] Project workspace exists and is writable: waqar-os/ in approved workspace.
- [x] Python available (Windows authoring environment): Python 3.12.10.
- [ ] Git installed (NOT found in current environment).
- [ ] PySide6 installed (NOT installed).
- [ ] pytest installed (NOT confirmed installed globally).
- [ ] Running on target Fedora KDE system (NO — currently Windows).

## Code readiness (safe local)
- [x] Governance/docs created.
- [x] Core models/tests created.
- [x] Division manifests created.
- [x] CLI entrypoints created.
- [ ] GUI smoke-tested on Fedora KDE.
- [ ] Fedora packaging tested.

## Physical deployment readiness (BLOCKED until approved/performed)
- [ ] Read-only hardware audit completed.
- [ ] Disk identities captured (model/serial/UUID), not inferred by size.
- [ ] Existing OS/data inventory completed.
- [ ] Backup plan completed.
- [ ] Backups restore-tested.
- [ ] Fedora Live USB verified (checksum/signature).
- [ ] Live boot tested (Wi-Fi/audio/input/graphics/suspend/monitor).
- [ ] Intel/NVIDIA MX330 compatibility assessed.
- [ ] Final SSD/HDD LUKS2+Btrfs layout approved.
- [ ] FINAL INSTALLATION APPROVAL REQUIRED issued and approved.
- [ ] Recovery media and LUKS recovery key plan verified.

## Explicitly not done
- No disk formatting/partitioning/encryption.
- No Windows deletion.
- No bootloader/EFI modification.
- No host software installation.
- No system configuration changes.
