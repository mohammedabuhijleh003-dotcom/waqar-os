# Installation (Planning Only — No Execution)

## Current state
No Fedora installation has been performed by this project. This document is a controlled plan.

## Preconditions (all required)
- Read-only hardware audit completed and recorded.
- Backups completed and restore-tested.
- Fedora stable KDE ISO verified (checksum/signature) from official source.
- Fedora Live hardware test completed (Wi-Fi, audio, keyboard, touchpad, graphics, suspend, external monitor).
- Final storage layout approved separately.
- Explicit approval for each destructive action.

## High-level flow
1. Boot Fedora KDE Live USB (user action).
2. Run read-only hardware audit.
3. Verify backups are accessible.
4. Confirm target disk identities (model/serial, not size alone).
5. Present FINAL INSTALLATION APPROVAL REQUIRED.
6. Only after explicit approval: install Fedora with approved LUKS2/Btrfs layout.
7. Reboot, verify Secure Boot/TPM/SELinux/firewalld.
8. Apply WAQAR OS desktop/app configuration (approval-gated).

## Never
- Never erase disks without explicit per-action approval.
- Never modify EFI/bootloader without explicit approval.
- Never assume disk identity.
