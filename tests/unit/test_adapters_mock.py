from command_center.integrations.base import CommandResult
from command_center.integrations.systemd_adapter import SystemdAdapter
from command_center.integrations.firewalld_adapter import FirewalldAdapter
from command_center.integrations.podman_adapter import PodmanAdapter
from command_center.integrations.libvirt_adapter import LibvirtAdapter


class FakeRunner:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def run(self, command, timeout=5):
        self.calls.append(command)
        key = tuple(command)
        return self.responses.get(key, CommandResult(ok=False, command=command, error="not mocked"))


def test_systemd_adapter_active():
    runner = FakeRunner({("systemctl","is-active","firewalld"): CommandResult(ok=True, command=["systemctl","is-active","firewalld"], stdout="active")})
    item = SystemdAdapter(runner).is_active("firewalld")
    assert item.state.value == "VERIFIED"
    assert "active" in item.detail


def test_firewalld_adapter_state_degraded():
    runner = FakeRunner({("firewall-cmd","--state"): CommandResult(ok=False, command=["firewall-cmd","--state"], stdout="not running", returncode=252)})
    item = FirewalldAdapter(runner).state()
    assert item.state.value == "DEGRADED"


def test_podman_not_installed():
    runner = FakeRunner({("podman","--version"): CommandResult(ok=False, command=["podman","--version"], error="File not found")})
    item = PodmanAdapter(runner).version()
    assert item.state.value == "NOT_INSTALLED"


def test_libvirt_domains_mock():
    runner = FakeRunner({("virsh","list","--all"): CommandResult(ok=True, command=["virsh","list","--all"], stdout=" Id   Name   State\n-------------------\n 1    vm1    running\n -    vm2    shut off\n")})
    item = LibvirtAdapter(runner).list_domains()
    assert item.state.value == "VERIFIED"
    assert item.evidence["count"] == 2
