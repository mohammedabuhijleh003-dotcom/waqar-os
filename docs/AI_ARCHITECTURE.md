# AI Architecture (WAQAR AI CORE)

## Goals
Support local AI and external AI providers with strict privacy/permission controls.

## Components
- **Provider Manager:** registers local/external providers, capabilities, cost/latency/privacy metadata.
- **Local Model Manager:** manages local runtime/model metadata (Ollama/llama.cpp-compatible adapters evaluated later).
- **Task Router:** chooses provider/model by task type, sensitivity, cost, latency, availability, context, user preference.
- **Agent Orchestrator:** runs bounded workflows with human approval checkpoints.
- **Permission Manager:** enforces data-class and action gates.
- **Context Manager:** assembles minimal context; redacts secrets/sensitive fields.
- **Usage Monitor:** tracks tokens/time/cost estimates locally.
- **Audit Logger:** logs metadata (no secrets, no raw sensitive payloads by default).
- **Integration Settings:** user-controlled provider enablement.

## Data classes
- PUBLIC: may be sent externally with approval.
- PROJECT_LOCAL: local by default; external only with explicit approval and redaction.
- SENSITIVE: personal/CTF-private/research; external only with explicit approval and strong redaction.
- SECRET: passwords, API keys, SSH keys, cookies, encryption keys, private docs, personal account info, browser profiles — NEVER sent externally.

## Hard rules
- No unrestricted root for agents.
- No agent self-approval.
- No automatic transmission of secrets/private files.
- AI suggestions are not verified facts.
- External provider use requires explicit approval and verified provider docs.

## Provider status
No providers enabled by default in this repo. All integrations are stubs/planned until configured and approved.
