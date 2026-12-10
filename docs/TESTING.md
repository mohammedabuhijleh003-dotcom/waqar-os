# Testing

## Local (Windows workspace, safe)
- python -m pytest -q — unit tests for core models, registry validation, CTF workspace planner.

## What local tests prove
- Python domain logic, schema validation, path planning, status model behavior.

## What local tests do NOT prove
- Fedora compatibility, KDE/Qt runtime behavior, SELinux/firewalld/podman/libvirt integration, hardware/driver behavior, real security posture.

## Fedora validation (planned)
- Run pytest in venv on Fedora.
- Launch GUI with PySide6.
- Verify read-only probes against real system.
- Validate SELinux enforcing, firewalld active, LUKS presence, systemd units, display/hybrid graphics.
