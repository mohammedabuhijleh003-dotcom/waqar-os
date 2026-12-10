from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path

from command_center.core.status import StatusItem, StatusState, unknown


def _read_os_release() -> dict[str, str]:
    data: dict[str, str] = {}
    p = Path("/etc/os-release")
    if not p.exists():
        return data
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip().strip('"')
    return data


def probe_basic_environment() -> list[StatusItem]:
    items: list[StatusItem] = []
    items.append(StatusItem(
        name="python", state=StatusState.VERIFIED,
        detail=f"Python {platform.python_version()} on {platform.system()} {platform.release()}",
        source="python:platform",
        evidence={"version": platform.python_version(), "system": platform.system(), "release": platform.release(), "machine": platform.machine()},
    ))
    cwd = Path.cwd()
    items.append(StatusItem("project_workspace", StatusState.VERIFIED, f"Workspace: {cwd}", "filesystem:cwd", evidence={"cwd": str(cwd)}))

    for cmd_name in ["git", "podman", "virsh", "qemu-system-x86_64", "flatpak", "firewall-cmd", "getenforce"]:
        found = shutil.which(cmd_name)
        if found:
            items.append(StatusItem(cmd_name, StatusState.VERIFIED, f"Found: {found}", "shutil.which", {"path": found}))
        else:
            items.append(StatusItem(cmd_name, StatusState.NOT_INSTALLED, f"{cmd_name} not found in PATH", "shutil.which"))

    try:
        import PySide6  # type: ignore
        version = getattr(PySide6, "__version__", "unknown")
        items.append(StatusItem("pyside6", StatusState.VERIFIED, f"PySide6 available ({version})", "python:import", {"version": version}))
    except Exception:
        items.append(StatusItem("pyside6", StatusState.NOT_INSTALLED, "PySide6 not installed; GUI cannot be launched in this environment", "python:import"))

    osr = _read_os_release()
    if osr:
        is_fedora = osr.get("ID", "").lower() == "fedora"
        pretty = osr.get("PRETTY_NAME", "Linux")
        items.append(StatusItem(
            name="fedora_target", state=StatusState.VERIFIED if is_fedora else StatusState.DEGRADED,
            detail=pretty + (" (target match)" if is_fedora else " (not Fedora target)"),
            source="/etc/os-release", evidence={"id": osr.get("ID", ""), "version": osr.get("VERSION", "")},
        ))
    else:
        items.append(unknown("fedora_target", "Not running on Linux / /etc/os-release unavailable; Fedora-native validation not possible", "platform:/etc/os-release"))

    # Host security posture checks - only meaningful on Linux; otherwise UNKNOWN.
    if platform.system().lower() == "linux":
        # SELinux
        getenforce = shutil.which("getenforce")
        if getenforce:
            import subprocess
            try:
                p = subprocess.run([getenforce], capture_output=True, text=True, timeout=3, check=False)
                val = (p.stdout or "").strip() or "unknown"
                state = StatusState.VERIFIED if val.lower() == "enforcing" else StatusState.DEGRADED
                items.append(StatusItem("selinux", state, f"SELinux mode: {val}", "getenforce", {"mode": val}))
            except Exception as e:
                items.append(unknown("selinux", "getenforce failed", "getenforce", str(e)))
        else:
            items.append(unknown("selinux", "getenforce not available; cannot verify SELinux", "shutil.which"))

        fcmd = shutil.which("firewall-cmd")
        if fcmd:
            import subprocess
            try:
                p = subprocess.run([fcmd, "--state"], capture_output=True, text=True, timeout=3, check=False)
                val = (p.stdout or p.stderr or "").strip()
                state = StatusState.VERIFIED if "running" in val.lower() else StatusState.DEGRADED
                items.append(StatusItem("firewalld", state, f"firewalld state: {val}", "firewall-cmd --state", {"state": val}))
            except Exception as e:
                items.append(unknown("firewalld", "firewall-cmd check failed", "firewall-cmd", str(e)))
        else:
            items.append(unknown("firewalld", "firewall-cmd not available; cannot verify firewalld", "shutil.which"))
    else:
        items.append(unknown("selinux", "Not on Linux target; cannot verify SELinux", "platform"))
        items.append(unknown("firewalld", "Not on Linux target; cannot verify firewalld", "platform"))

    for name in ["luks2", "btrfs", "secure_boot", "tpm"]:
        items.append(unknown(name, "Not verified in this environment (requires target Fedora host read-only inspection)", "not-checked"))

    return items


def summarize_states(items: list[StatusItem]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for item in items:
        summary[item.state.value] = summary.get(item.state.value, 0) + 1
    return summary
