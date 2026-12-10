from command_center.core.status import StatusItem, StatusState, unknown, planned


def test_status_item_to_dict():
    item = StatusItem(name="x", state=StatusState.UNKNOWN, detail="d", source="s")
    d = item.to_dict()
    assert d["name"] == "x"
    assert d["state"] == "UNKNOWN"
    assert d["source"] == "s"
    assert "checked_at" in d


def test_unknown_helper():
    item = unknown("selinux", "not checked", "none")
    assert item.state == StatusState.UNKNOWN
    assert item.is_verified is False


def test_planned_helper():
    item = planned("feature", "later")
    assert item.state == StatusState.PLANNED
