# Recovery Plan

## Goals
Recover from boot failure, update issues, bad config, or lost credentials with minimal data loss.

## Rules
- Keep LUKS recovery materials offline and secure.
- Test backup restoration.
- Do not store keys in Git.
- Do not perform destructive recovery steps without approval.

## Recovery artifacts (planned)
- LUKS2 passphrase + recovery key (offline).
- Fedora install USB / rescue media.
- Backup manifest and restore procedure.
- System config snapshots/exports (safe configs only).

## Scenarios
- **Bad update/config:** boot previous snapshot/entry; rollback package changes via rpm-ostree/DNF history as appropriate.
- **Bootloader issue:** use Fedora rescue media; inspect EFI entries read-only first.
- **Forgotten LUKS passphrase:** data unavailable without valid key (by design). Emphasizes backup/recovery key discipline.
- **Disk failure:** restore from verified external backup.

## Status
Planning document only. No recovery media created, no keys generated, no disk actions taken.
