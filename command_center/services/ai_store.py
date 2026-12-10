from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from command_center.core.ai import DataClass, ProviderKind, ProviderProfile, RouteRequest
from command_center.services.ai_router import route


DEFAULT_PROVIDERS = [
    ProviderProfile(name="local-ollama", kind=ProviderKind.LOCAL, enabled=False, approved_for=[DataClass.PUBLIC, DataClass.PROJECT_LOCAL, DataClass.SENSITIVE], supports=["chat","code","summarize"], notes="Local Ollama (not installed/configured by default)."),
    ProviderProfile(name="openai-compatible", kind=ProviderKind.EXTERNAL, enabled=False, approved_for=[DataClass.PUBLIC], supports=["chat","code","summarize"], notes="External provider; requires explicit approval and API key outside repo."),
    ProviderProfile(name="claude-compatible", kind=ProviderKind.EXTERNAL, enabled=False, approved_for=[DataClass.PUBLIC], supports=["chat","code","summarize"], notes="External provider; requires explicit approval and API key outside repo."),
]


class AIConfigStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save([asdict(p) for p in DEFAULT_PROVIDERS])

    def load(self) -> list[dict[str, Any]]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, providers: list[dict[str, Any]]) -> None:
        self.path.write_text(json.dumps(providers, indent=2, ensure_ascii=False), encoding="utf-8")

    def route_preview(self, task_type: str, data_class: str, preferred: str | None = None) -> dict[str, Any]:
        providers = []
        for p in self.load():
            providers.append(ProviderProfile(
                name=p["name"], kind=ProviderKind(p["kind"]), enabled=bool(p.get("enabled", False)),
                approved_for=[DataClass(x) for x in p.get("approved_for", ["PUBLIC"])],
                supports=list(p.get("supports", [])), notes=p.get("notes", ""),
            ))
        req = RouteRequest(task_type=task_type, data_class=DataClass(data_class), preferred_provider=preferred)
        decision = route(req, providers)
        return {"provider": decision.provider, "allowed": decision.allowed, "requires_user_approval": decision.requires_user_approval, "reason": decision.reason}
