# Storage Plan (Design Only — No Execution)

## Approved direction (architectural)
- SSD 256GB: Fedora KDE, LUKS2, Btrfs, primary OS.
- HDD 1TB: LUKS2, CTF/projects/VMs/research/archives/personal data.
- Replace Windows eventually (separate explicit approval required).

## Proposed layout (DRAFT, not final)
Requires read-only audit, backup verification, and separate explicit approval before any change.

### SSD (256GB) — GPT
- EFI System Partition: 1 GiB (FAT32) — bootloader/UKI support.
- /boot (optional if not UKI): 2 GiB (ext4) — only if needed.
- LUKS2 encrypted Btrfs container: remaining space.
  - subvol @ -> /
  - subvol @home -> /home
  - subvol @var_log -> /var/log
  - subvol @var_cache -> /var/cache
  - subvol @snapshots -> /.snapshots

### HDD (1TB) — GPT
- LUKS2 encrypted Btrfs (or ext4; decision pending) container.
  - /data/ctf
  - /data/projects
  - /data/vms
  - /data/research
  - /data/archives
  - /data/personal
  - /data/backups-local (not a substitute for external backup)

## Risks/notes
- 256GB SSD is tight; keep VM images/CTF large datasets on HDD.
- Btrfs snapshots consume space; configure retention.
- LUKS2 protects data at rest when powered off; not against compromised running system or weak passphrase.
- Recovery key/passphrase must be stored securely offline; never in Git.

## Required before any storage action
1. Read-only hardware audit with exact disk identities.
2. Complete backup of important data.
3. Restore test of backup.
4. Final layout with exact device models/paths.
5. Separate explicit approval per destructive action.
