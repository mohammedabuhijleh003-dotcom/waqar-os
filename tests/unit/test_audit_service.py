from pathlib import Path

from command_center.services.audit_service import log_action, read_audit_events


def test_audit_log_write_read(tmp_path: Path):
    log_action(tmp_path, "test.action", "ok", {"k": "v"})
    events = read_audit_events(tmp_path)
    assert len(events) == 1
    assert events[0]["action"] == "test.action"
    assert events[0]["result"] == "ok"
    assert events[0]["detail"]["k"] == "v"
