from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from command_center.core.status import StatusItem, StatusState, unknown


def _run(cmd: list[str], timeout: int = 3) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        return p.returncode, ((p.stdout or p.stderr or "").strip())[:4000]
    except Exception as e:
        return 1, str(e)


def probe_security() -> list[StatusItem]:
    items = []
    # SELinux
    if shutil.which("getenforce"):
        code, out = _run(["getenforce"])
        state = StatusState.VERIFIED if out.lower() == "enforcing" else (StatusState.DEGRADED if out else StatusState.UNKNOWN)
        items.append(StatusItem("selinux_enforcing", state, f"getenforce: {out or 'empty'}", "getenforce"))
    else:
        items.append(unknown("selinux_enforcing", "getenforce not available", "getenforce"))

    # firewalld
    if shutil.which("firewall-cmd"):
        code, out = _run(["firewall-cmd", "--state"])
        state = StatusState.VERIFIED if out.strip().lower() == "running" else StatusState.DEGRADED
        items.append(StatusItem("firewalld_active", state, f"firewall-cmd --state: {out}", "firewall-cmd"))
    else:
        items.append(unknown("firewalld_active", "firewall-cmd not available", "firewall-cmd"))

    # Secure Boot
    sb = Path("/sys/firmware/efi/efivars")
    if sb.exists():
        items.append(StatusItem("efi_system", StatusState.VERIFIED, "EFI variables present (UEFI boot)", "/sys/firmware/efi/efivars"))
    else:
        items.append(unknown("efi_system", "EFI vars not detected (may be BIOS/legacy or non-Linux)", "/sys/firmware/efi/efivars"))

    # LUKS (read-only check via lsblk)
    if shutil.which("lsblk"):
        code, out = _run(["lsblk", "-o", "NAME,TYPE,FSTYPE", "-n"])
        has_luks = "crypt" in out.lower() or "luks" in out.lower()
        items.append(StatusItem("luks_detected", StatusState.VERIFIED if has_luks else StatusState.UNKNOWN, "LUKS/crypt device detected in lsblk" if has_luks else "No LUKS/crypt device visible in lsblk output (not proof of absence)", "lsblk -o NAME,TYPE,FSTYPE"))
    else:
        items.append(unknown("luks_detected", "lsblk not available", "lsblk"))
    return items
