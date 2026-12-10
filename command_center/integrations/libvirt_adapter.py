from __future__ import annotations

from command_center.core.status import StatusItem, StatusState, unknown
from command_center.integrations.base import CommandRunner, SubprocessRunner


class LibvirtAdapter:
    def __init__(self, runner: CommandRunner | None = None) -> None:
        self.runner = runner or SubprocessRunner()

    def virsh_version(self) -> StatusItem:
        res = self.runner.run(["virsh", "--version"])
        if res.error or not res.ok:
            return StatusItem(name="libvirt", state=StatusState.NOT_INSTALLED, detail="virsh/libvirt not available", source="virsh --version", error=res.error or res.stderr)
        return StatusItem(name="libvirt", state=StatusState.VERIFIED, detail=f"virsh {res.stdout}", source="virsh --version")

    def list_domains(self) -> StatusItem:
        res = self.runner.run(["virsh", "list", "--all"])
        if res.error or not res.ok:
            return unknown("libvirt-domains", "cannot list domains (libvirt unavailable or permissions)", "virsh list --all", res.error or res.stderr)
        lines = [l for l in res.stdout.splitlines() if l.strip() and not l.strip().startswith("Id") and not set(l.strip()) == {"-"}]
        return StatusItem(name="libvirt-domains", state=StatusState.VERIFIED, detail=f"{len(lines)} domains listed", source="virsh list --all", evidence={"count": len(lines)})
