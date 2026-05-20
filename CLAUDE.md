---
category: private
description: Minimal Telegram bot with Claude AI tool-use integration (Docker/Python)
name: tg-claude
repo: deios0/tg-claude
stack:
- docker
- python
updated_at: '2026-03-30'
zone: personal
---



# tg-claude

## Workspace Rules
> Part of CCode workspace. Read and follow:
> - `Hub/rules/common.md` — applies to ALL projects
> - `Hub/rules/private.md` — Private-specific rules

> Minimal but complete Telegram bot with Claude tool use. Clone, configure, launch.

## Tech Stack

Docker,Python

## Development Commands

```bash
pip install -r requirements.txt

docker compose up -d
```

## Project Structure

```
  app/
  data/
  Dockerfile
  README.md
  docker-compose.yml
  docker-compose.yml
```

## Key Files

- `README.md`
- `.env.example` — environment template
- `docker-compose.yml` — container setup

## Dev Protocol

See `Hub/playbook/dev-protocol.md` for the canonical Dev Protocol (git workflow, testing, secrets, authorship, Brain/learning hooks, cross-project boundaries).

## Brain Lessons
<!-- brain:managed — do not edit manually, Brain Service updates this section -->

## Rules generation (auto-injected from Brain)

Rules for this project come from **Brain v4.1** (MySQL + Qdrant) — auto-injected at `UserPromptSubmit` via `Hub/hooks/rules-inject.sh`. Full reference: [`ccode-hub:docs/rules-generation.md`](../Hub/docs/rules-generation.md) or [`Hub/docs/rules-generation.md`](../../Hub/docs/rules-generation.md). 33 eager rules (guardrail + identity) inject as full bodies, on-demand rules surface as index + `bridge_brain(action="search_rules")`. Nightly cron 06:00 UTC auto-promotes/demotes by `usage_30d`.

MD files in `Hub/rules/{common,private,eodhd}.md` are file fallback (untouched). Brain rule `ea24d87a-bf0e-4f2e-9163-ac745b033384` is the canonical short summary.

