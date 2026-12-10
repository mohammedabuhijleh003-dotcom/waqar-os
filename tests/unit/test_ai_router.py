from command_center.core.ai import DataClass, ProviderKind, ProviderProfile, RouteRequest
from command_center.services.ai_router import route


def test_secret_never_routed():
    providers = [ProviderProfile(name="local", kind=ProviderKind.LOCAL, enabled=True, approved_for=[DataClass.PUBLIC])]
    d = route(RouteRequest(task_type="chat", data_class=DataClass.SECRET), providers)
    assert d.allowed is False
    assert d.provider is None


def test_local_preferred_for_sensitive():
    providers = [
        ProviderProfile(name="cloud", kind=ProviderKind.EXTERNAL, enabled=True, approved_for=[DataClass.PUBLIC, DataClass.SENSITIVE]),
        ProviderProfile(name="local", kind=ProviderKind.LOCAL, enabled=True, approved_for=[DataClass.PUBLIC, DataClass.PROJECT_LOCAL, DataClass.SENSITIVE]),
    ]
    d = route(RouteRequest(task_type="summarize", data_class=DataClass.SENSITIVE), providers)
    assert d.allowed is True
    assert d.provider == "local"


def test_public_external_requires_approval():
    providers = [ProviderProfile(name="cloud", kind=ProviderKind.EXTERNAL, enabled=True, approved_for=[DataClass.PUBLIC])]
    d = route(RouteRequest(task_type="explain", data_class=DataClass.PUBLIC), providers)
    assert d.allowed is True
    assert d.requires_user_approval is True
