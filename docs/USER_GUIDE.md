# User Guide (Initial)

## Current usable components (workspace-local)
- python -m command_center.app.cli status — prints safe local/read-only status report (no host changes).
- python -m command_center.app.cli divisions — lists 16 division manifests.
- python -m command_center.app.cli ctf-init --root <path> --competition "Name" — creates a local CTF workspace structure (non-destructive; creates folders/files only in specified path).
- python -m command_center.app.main — launches GUI only if PySide6 is installed; otherwise prints safe fallback message.

## WAQAR COMMAND GUI
The GUI is a foundation shell. On Fedora KDE with PySide6 installed, it shows module navigation and status panels. It does not perform privileged actions.

## Safety
All commands above are local/project-scoped. Do not run destructive system commands. Deployment to Fedora requires approved steps in docs/INSTALLATION.md.
