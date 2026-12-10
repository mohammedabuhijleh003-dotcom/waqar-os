# WAQAR OS Deployment Runbook (Controlled)

## Status
- This runbook prepares deployment. It does **not** authorize or perform destructive actions.
- Physical install requires: read-only audit, backup+restore test, final storage plan, and **FINAL INSTALLATION APPROVAL REQUIRED** (separate explicit approval per destructive action).

## Phase A — Read-only hardware audit (target Dell laptop, Fedora Live)
Commands are read-only. Obtain explicit approval before running on host.
- Identify disks by model/serial/WWN: lsblk -o NAME,MODEL,SERIAL,SIZE,TYPE,FSTYPE,TRAN,ROTA,MOUNTPOINTS,UUID
- Record firmware mode/Secure Boot state (read-only).
- Record GPU/network hardware.
- Save output to external backup media.

## Phase B — Backup & restore verification
- Back up personal data from existing Windows/disk.
- Perform restore test to confirm backup is readable.
- Do not proceed without verified restore.

## Phase C — Fedora Live verification
- Boot official Fedora KDE stable Live USB.
- Verify Wi-Fi, audio, keyboard, touchpad, suspend, external 27" 144Hz monitor, Intel/MX330 behavior.
- No install yet.

## Phase D — Final storage design (after audit)
- Produce exact layout using verified disk IDs (not size guesses).
- Present FINAL INSTALLATION APPROVAL REQUIRED including: exact disk models/IDs, existing layout, proposed layout, what will be erased, Windows removal statement, encryption config, backup verification result, recovery plan, risks.

## Phase E — Installation (only after explicit per-action approval)
- User performs approved Fedora install.
- After install: apply post-install template manually (reviewed).

## Phase F — WAQAR OS native deployment (Fedora)
- Copy waqar-os/ repo to Fedora.
- Create venv; install project (pip install -e .[gui,dev]) after approval.
- Run python -m pytest -q.
- Run python -m command_center.app.cli status.
- Launch waqar-command.

## What this environment can do now
- Build/test project code in workspace.
- Generate deployment artifacts/templates.
- Cannot boot USB, cannot access Dell firmware/disks, cannot install Fedora on physical hardware.
