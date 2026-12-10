from __future__ import annotations

from command_center.core.status import StatusItem, StatusState, unknown
from command_center.integrations.base import CommandRunner, SubprocessRunner


class PodmanAdapter:
    def __init__(self, runner: CommandRunner | None = None) -> None:
        self.runner = runner or SubprocessRunner()

    def version(self) -> StatusItem:
        res = self.runner.run(["podman", "--version"])
        if res.error or not res.ok:
            return StatusItem(name="podman", state=StatusState.NOT_INSTALLED, detail="podman not available", source="podman --version", error=res.error or res.stderr)
        return StatusItem(name="podman", state=StatusState.VERIFIED, detail=res.stdout, source="podman --version")

    def images(self) -> StatusItem:
        res = self.runner.run(["podman", "images", "--format", "{{.Repository}}:{{.Tag}}"])
        if res.error or not res.ok:
            return unknown("podman-images", "cannot list images (podman unavailable or not configured)", "podman images", res.error or res.stderr)
        lines = [l for l in res.stdout.splitlines() if l.strip()]
        return StatusItem(name="podman-images", state=StatusState.VERIFIED, detail=f"{len(lines)} images", source="podman images", evidence={"count": len(lines)})
