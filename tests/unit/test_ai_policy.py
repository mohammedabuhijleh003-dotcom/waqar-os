from command_center.core.ai import DataClass, ProviderKind, ProviderProfile, RouteRequest
from command_center.services.ai_router import route


def test_secret_never_routed_even_if_provider_enabled():
    providers = [ProviderProfile(name="local", kind=ProviderKind.LOCAL, enabled=True, approved_for=[DataClass.PUBLIC, DataClass.PROJECT_LOCAL, DataClass.SENSITIVE])]
    d = route(RouteRequest(task_type="x", data_class=DataClass.SECRET), providers)
    assert d.allowed is False and d.provider is None


def test_project_local_prefers_local():
    providers = [
        ProviderProfile(name="ext", kind=ProviderKind.EXTERNAL, enabled=True, approved_for=[DataClass.PUBLIC, DataClass.PROJECT_LOCAL]),
        ProviderProfile(name="loc", kind=ProviderKind.LOCAL, enabled=True, approved_for=[DataClass.PUBLIC, DataClass.PROJECT_LOCAL]),
    ]
    d = route(RouteRequest(task_type="x", data_class=DataClass.PROJECT_LOCAL), providers)
    assert d.allowed is True and d.provider == "loc"


def test_sensitive_blocked_without_local():
    providers = [ProviderProfile(name="ext", kind=ProviderKind.EXTERNAL, enabled=True, approved_for=[DataClass.PUBLIC, DataClass.SENSITIVE])]
    d = route(RouteRequest(task_type="x", data_class=DataClass.SENSITIVE), providers)
    assert d.allowed is False


def test_disabled_provider_not_used():
    providers = [ProviderProfile(name="local", kind=ProviderKind.LOCAL, enabled=False, approved_for=[DataClass.PUBLIC])]
    d = route(RouteRequest(task_type="x", data_class=DataClass.PUBLIC), providers)
    assert d.allowed is False
