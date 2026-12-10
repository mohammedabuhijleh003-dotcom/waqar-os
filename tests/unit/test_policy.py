from command_center.core.policy import ActionClass, ActionRequest, Decision, evaluate


def test_green_allowed():
    req = ActionRequest("local-read", "read local file", ActionClass.GREEN)
    d = evaluate(req)
    assert d.decision == Decision.ALLOW


def test_yellow_requires_approval():
    req = ActionRequest("install-pkg", "install package", ActionClass.YELLOW, affects_host=True)
    d = evaluate(req)
    assert d.decision == Decision.REQUIRE_APPROVAL
    d2 = evaluate(req, explicit_approval=True)
    assert d2.decision == Decision.ALLOW


def test_red_denied_by_default():
    req = ActionRequest("format-disk", "format disk", ActionClass.RED, affects_disk=True, reversible=False)
    d = evaluate(req)
    assert d.decision == Decision.DENY_BY_DEFAULT


def test_green_with_sensitive_flags_escalates():
    req = ActionRequest("oops", "badly classified", ActionClass.GREEN, requires_root=True)
    d = evaluate(req)
    assert d.decision == Decision.REQUIRE_APPROVAL
