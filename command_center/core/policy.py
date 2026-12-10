from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ActionClass(str, Enum):
    GREEN = "GREEN"    # safe, project-local/reversible
    YELLOW = "YELLOW"  # explicit approval required
    RED = "RED"        # separate explicit approval per action; destructive/sensitive


class Decision(str, Enum):
    ALLOW = "ALLOW"
    REQUIRE_APPROVAL = "REQUIRE_APPROVAL"
    DENY_BY_DEFAULT = "DENY_BY_DEFAULT"


@dataclass(frozen=True, slots=True)
class ActionRequest:
    action_id: str
    description: str
    action_class: ActionClass
    target: str = "local"
    reversible: bool = True
    requires_root: bool = False
    affects_host: bool = False
    affects_disk: bool = False
    affects_boot: bool = False
    transmits_external: bool = False
    contains_secrets: bool = False


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    decision: Decision
    reason: str
    action: ActionRequest


def evaluate(action: ActionRequest, *, explicit_approval: bool = False) -> PolicyDecision:
    # Hard denies by default for destructive physical actions.
    if action.action_class == ActionClass.RED:
        if explicit_approval:
            return PolicyDecision(Decision.REQUIRE_APPROVAL, "RED action has explicit approval flag but must still be executed only via a separately approved manual/controlled runbook; never automatic.", action)
        return PolicyDecision(Decision.DENY_BY_DEFAULT, "RED action requires separate explicit approval per action and controlled execution.", action)

    if action.action_class == ActionClass.YELLOW:
        if explicit_approval:
            return PolicyDecision(Decision.ALLOW, "YELLOW action explicitly approved.", action)
        return PolicyDecision(Decision.REQUIRE_APPROVAL, "YELLOW action requires explicit approval before execution.", action)

    # GREEN
    if action.affects_disk or action.affects_boot or action.requires_root or action.transmits_external:
        return PolicyDecision(Decision.REQUIRE_APPROVAL, "Action marked GREEN but has sensitive flags; requires review/approval.", action)
    return PolicyDecision(Decision.ALLOW, "GREEN action allowed within approved project-local scope.", action)
