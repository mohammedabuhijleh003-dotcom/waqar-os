from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(slots=True)
class CommandResult:
    ok: bool
    command: list[str]
    stdout: str = ""
    stderr: str = ""
    returncode: int = 0
    error: str | None = None


@runtime_checkable
class CommandRunner(Protocol):
    def run(self, command: list[str], timeout: int = 5) -> CommandResult:
        ...


class SubprocessRunner:
    """Read-only command runner. Does not elevate privileges."""

    def run(self, command: list[str], timeout: int = 5) -> CommandResult:
        import subprocess

        try:
            p = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
            return CommandResult(
                ok=p.returncode == 0,
                command=list(command),
                stdout=(p.stdout or "").strip(),
                stderr=(p.stderr or "").strip(),
                returncode=p.returncode,
            )
        except Exception as e:
            return CommandResult(ok=False, command=list(command), error=str(e), returncode=1)
