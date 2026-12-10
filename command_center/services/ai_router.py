from __future__ import annotations

from command_center.core.ai import DataClass, ProviderProfile, RouteDecision, RouteRequest


def route(request: RouteRequest, providers: list[ProviderProfile]) -> RouteDecision:
    if request.data_class == DataClass.SECRET:
        return RouteDecision(
            provider=None,
            allowed=False,
            requires_user_approval=False,
            reason="SECRET data cannot be routed to any AI provider. Handle locally with approved secure workflow only.",
        )

    enabled = [p for p in providers if p.enabled and p.can_handle(request.data_class)]
    if request.preferred_provider:
        for p in enabled:
            if p.name == request.preferred_provider:
                return RouteDecision(
                    provider=p.name,
                    allowed=True,
                    requires_user_approval=(p.kind.value == "external" or request.data_class != DataClass.PUBLIC),
                    reason="Preferred provider selected; approval required per policy.",
                )

    # Prefer local for sensitive/project-local.
    if request.data_class in {DataClass.SENSITIVE, DataClass.PROJECT_LOCAL}:
        local = [p for p in enabled if p.kind.value == "local"]
        if local:
            return RouteDecision(local[0].name, "Local provider selected for sensitive/project-local data.", True, True)
        return RouteDecision(None, "No approved local provider available for sensitive/project-local data.", False, True)

    # PUBLIC can use enabled provider but still requires explicit approval for external send in real use.
    if enabled:
        p = enabled[0]
        return RouteDecision(p.name, "Provider available for PUBLIC data.", True, p.kind.value == "external")
    return RouteDecision(None, "No enabled provider configured.", False, True)
