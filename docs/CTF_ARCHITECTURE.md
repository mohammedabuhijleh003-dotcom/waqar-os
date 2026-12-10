# CTF Architecture (Deep CTF Operations)

## Modules
Competition Hub, Challenge Manager, Category Rooms, Workspace Generator, Notes Manager, Writeup Studio, Flag Registry, Team Operations, Progress Analytics, Resource Library, Competition Archive, Post-Competition Review.

## Categories
Web, Crypto, Forensics, OSINT, Pwn, Reverse Engineering, Misc, Programming, AI Security, Network.

## Data model
- Competition: name, event, dates, team, notes, status.
- Challenge: id, competition, name, category, difficulty, description, attachments metadata, workspace path, status, tags.
- Note/Finding/Writeup: markdown content stored locally.
- Flag: value stored locally, redacted in UI by default, never auto-shared.

## Workspace layout
`	ext
CTF/
  <competition>/
    Web/ Crypto/ Forensics/ OSINT/ Pwn/ Reverse/ Misc/ Programming/ AI/ Network/
    Notes/
    Writeups/
    Reports/
    .waqar/competition.yaml
`

## Privacy
All CTF data local by default. No automatic publish/share. Exports require explicit user action.

## Implementation status
- Implemented: domain models, workspace planner/generator (safe local path creation), manifest schema, unit tests.
- Planned: GUI, SQLite index, team sync (approval-gated), attachment hashing, timeline analytics.
