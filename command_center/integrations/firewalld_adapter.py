from __future__ import annotations

from command_center.core.status import StatusItem, StatusState, unknown
from command_center.integrations.base import CommandRunner, SubprocessRunner


class FirewalldAdapter:
    def __init__(self, runner: CommandRunner | None = None) -> None:
        self.runner = runner or SubprocessRunner()

    def state(self) -> StatusItem:
        res = self.runner.run(["firewall-cmd", "--state"])
        if res.error:
            return unknown("firewalld", "firewall-cmd unavailable/failed", "firewall-cmd --state", res.error)
        out = (res.stdout or res.stderr).strip()
        state = StatusState.VERIFIED if out.lower() == "running" else StatusState.DEGRADED
        return StatusItem(name="firewalld", state=state, detail=f"firewalld: {out}", source="firewall-cmd --state")

    def default_zone(self) -> StatusItem:
        res = self.runner.run(["firewall-cmd", "--get-default-zone"])
        if res.error or not res.ok:
            return unknown("firewalld-zone", "could not read default zone", "firewall-cmd --get-default-zone", res.error or res.stderr)
        return StatusItem(name="firewalld-zone", state=StatusState.VERIFIED, detail=f"default zone: {res.stdout}", source="firewall-cmd --get-default-zone")
