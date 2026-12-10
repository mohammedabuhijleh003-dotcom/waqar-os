from __future__ import annotations

from command_center.core.status import StatusItem, StatusState, unknown
from command_center.integrations.base import CommandRunner, SubprocessRunner


class SystemdAdapter:
    def __init__(self, runner: CommandRunner | None = None) -> None:
        self.runner = runner or SubprocessRunner()

    def is_active(self, unit: str) -> StatusItem:
        res = self.runner.run(["systemctl", "is-active", unit])
        if res.error:
            return unknown(f"systemd:{unit}", "systemctl unavailable/failed", "systemctl is-active", res.error)
        state = StatusState.VERIFIED if res.stdout == "active" else StatusState.DEGRADED
        return StatusItem(name=f"systemd:{unit}", state=state, detail=f"{unit}: {res.stdout or res.stderr}", source="systemctl is-active")

    def is_enabled(self, unit: str) -> StatusItem:
        res = self.runner.run(["systemctl", "is-enabled", unit])
        if res.error:
            return unknown(f"systemd-enabled:{unit}", "systemctl unavailable/failed", "systemctl is-enabled", res.error)
        state = StatusState.VERIFIED if res.stdout == "enabled" else StatusState.DEGRADED
        return StatusItem(name=f"systemd-enabled:{unit}", state=state, detail=f"{unit}: {res.stdout or res.stderr}", source="systemctl is-enabled")
