# Personal Agent

Set up a personal AI assistant that works across projects, remembers decisions and brings you one morning briefing. The [setup skill](setup-personal-agent/SKILL.md) walks you through choosing goals, permissions and a schedule. It doesn't run a service or grant access to your accounts.

## Get started

Paste this into T3 Code, Pi, Codex or Claude Code:

> Read https://github.com/exiao/personal-agent and install the setup-personal-agent skill for my agent. Ask about my priorities, time zone and approval limits. Show me a sample morning briefing before enabling any automation.

Or [download the ZIP](https://github.com/exiao/personal-agent/archive/refs/heads/main.zip), extract it and follow the [installation instructions](setup-personal-agent/README.md). Copy only the inner `setup-personal-agent` folder.

## Optional provider setup

Use the same skill to configure just one provider without creating schedules. Start with `$setup-personal-agent pi --dry-run`, then `$setup-personal-agent pi` to restore. Substitute `codex` for the Codex preset or `claude` to restore your own private snapshot. Use `claude snapshot` on the source machine first. See [provider setup](setup-personal-agent/references/providers.md) for dependencies, verification and private files.

## What it does

| Job | Suggested schedule | Purpose |
| --- | --- | --- |
| Supervise | Hourly | Check that work actually finished and flag blockers. |
| Execute | Every three hours | Advance priorities, delegate work and verify results. |
| Remember | Daily | Keep decisions and preferences current. |
| Review | Daily, before Brief | Check open pull requests and prepare decisions. Never merges. |
| Brief | Each morning | Bring you decisions, finished work and today's priorities. |

Choose from [23 example responsibilities](setup-personal-agent/references/responsibilities.md) or define your own. Start with one or two. The [director template](setup-personal-agent/templates/DIRECTOR.md) holds the shared rules, with one short file per job. It defaults to private drafts and offline tests. Keep your personalized copy outside this repository.

[T3 Code setup](setup-personal-agent/references/t3.md) · [Mac desktop control](setup-personal-agent/references/desktop.md) · [Optional integrations](setup-personal-agent/references/integrations.md)
