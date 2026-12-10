from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path

from command_center.core.status import StatusItem, StatusState, unknown


def _run(cmd: list[str], timeout: int = 3) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        out = (p.stdout or p.stderr or "").strip()
        return p.returncode, out[:4000]
    except Exception as e:
        return 1, str(e)


def probe_storage() -> list[StatusItem]:
    items = []
    try:
        usage = shutil.disk_usage(Path.cwd().anchor or "/")
        total = usage.total / (1024**3)
        used = usage.used / (1024**3)
        free = usage.free / (1024**3)
        pct = (usage.used / usage.total * 100) if usage.total else 0
        state = StatusState.VERIFIED if pct < 90 else StatusState.DEGRADED
        items.append(StatusItem("workspace_disk_usage", state, f"Used {used:.1f} GiB / {total:.1f} GiB ({pct:.1f}%), free {free:.1f} GiB", "shutil.disk_usage", {"total_gib": round(total,2), "used_gib": round(used,2), "free_gib": round(free,2), "pct": round(pct,2)}))
    except Exception as e:
        items.append(unknown("workspace_disk_usage", "Could not read disk usage", "shutil.disk_usage", str(e)))

    if platform.system().lower() == "linux":
        code, out = _run(["lsblk", "-o", "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL", "-n"])
        if code == 0 and out:
            items.append(StatusItem("lsblk", StatusState.VERIFIED, "Block devices enumerated (read-only)", "lsblk", {"output": out}))
        else:
            items.append(unknown("lsblk", "lsblk unavailable or failed", "lsblk", out))
        mounts = Path("/proc/mounts")
        if mounts.exists():
            items.append(StatusItem("mounts", StatusState.VERIFIED, f"/proc/mounts readable ({len(mounts.read_text(errors='ignore').splitlines())} entries)", "/proc/mounts"))
    else:
        items.append(unknown("lsblk", "Not on Linux; block-device probe unavailable", "platform"))
    return items


def probe_network() -> list[StatusItem]:
    items = []
    if platform.system().lower() == "linux":
        code, out = _run(["ip", "-br", "link"])
        if code == 0:
            items.append(StatusItem("interfaces", StatusState.VERIFIED, "Interfaces enumerated (read-only)", "ip -br link", {"output": out}))
        else:
            items.append(unknown("interfaces", "ip command unavailable", "ip"))
        code, out = _run(["resolvectl", "status"])
        if code == 0:
            items.append(StatusItem("dns", StatusState.VERIFIED, "DNS resolver status captured", "resolvectl status", {"output": out[:1000]}))
        else:
            items.append(unknown("dns", "resolvectl unavailable", "resolvectl"))
    else:
        items.append(unknown("interfaces", "Not on Linux; network probe limited", "platform"))
        items.append(unknown("dns", "Not on Linux; DNS probe limited", "platform"))
    # local hostname (safe)
    items.append(StatusItem("hostname", StatusState.VERIFIED, f"Hostname: {platform.node()}", "platform.node"))
    return items


def probe_hardware() -> list[StatusItem]:
    items = []
    items.append(StatusItem("cpu", StatusState.VERIFIED, f"{platform.processor() or platform.machine()} ({os.cpu_count() or '?'} logical CPUs)", "platform/os.cpu_count"))
    if platform.system().lower() == "linux":
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            txt = meminfo.read_text(errors="ignore")
            total = next((l for l in txt.splitlines() if l.startswith("MemTotal")), "MemTotal: unknown")
            avail = next((l for l in txt.splitlines() if l.startswith("MemAvailable")), "MemAvailable: unknown")
            items.append(StatusItem("memory", StatusState.VERIFIED, f"{total}; {avail}", "/proc/meminfo"))
        else:
            items.append(unknown("memory", "/proc/meminfo not available", "/proc/meminfo"))
        code, out = _run(["lspci"])
        if code == 0:
            gpus = [l for l in out.splitlines() if "VGA" in l or "3D" in l or "Display" in l]
            items.append(StatusItem("gpu", StatusState.VERIFIED if gpus else StatusState.UNKNOWN, "\n".join(gpus) or "No GPU lines found", "lspci"))
        else:
            items.append(unknown("gpu", "lspci unavailable", "lspci"))
    else:
        items.append(unknown("memory", "Not on Linux; detailed memory probe unavailable", "platform"))
        items.append(unknown("gpu", "Not on Linux target; GPU probe unavailable (expected Intel Iris Xe + NVIDIA MX330 on target)", "platform"))
    return items
