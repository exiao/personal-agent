---
name: setup-personal-agent
description: Set up, migrate or audit a T3 personal director. Inspect or restore Pi, Claude Code or Codex presets on explicit request. Not for routine work or scheduled runs.
disable-model-invocation: true
---

# Set up a personal agent

## Choose the task

- `pi`, `claude` or `codex`: follow only that [provider's instructions](references/providers.md), then stop. A restore covers that provider's config only. A snapshot saves settings without applying them. Ask which provider if unclear.
- T3 question expiry only: follow the [expiry guide](references/t3-question-expiry/README.md), then stop.
- Mac desktop control only: follow [desktop control](references/desktop.md), then stop. Skip provider restores, director setup and scheduling.
- No target: start director discovery below. Never apply provider presets implicitly.
- In every path, `--dry-run`, check, inspect and audit mean read-only. Report differences and stop. Never expose secrets or unrelated conversations.

## Set up the director

1. Read project and provider instructions. Check the host, T3 projects, thread, providers, skills, board and schedules. Check other schedulers only with permission.
2. Confirm missing choices together. Ask for a name, private workspace, inbox, time zone, [priorities](references/responsibilities.md), allowed projects, exclusions, quiet data sources, providers and usage limits. Default to private drafts and offline tests. Get approval before global edits, installs, migrations or automation.
3. Back up affected files privately. Reuse the project and inbox without moving the checkout. Ignore `.agent/` in Git before adding preferences, memory, runs, artifacts or archives. Copy the [director template](templates/DIRECTOR.md) and its [role files](templates/director/) as private `DIRECTOR.md` and `director/`. Fill in the shared file. Include only selected duties, projects, evidence, outputs and review times.
4. Use one local board with exclusive claims. Record access steps without credentials. Migrate only confirmed unfinished work. Preserve holds, evidence, dates and dependencies, never permissions. Compare totals and sample records before retiring anything. Get approval before disabling old systems.
5. Point project instructions to the private playbook. Preserve existing rules, working directories and delegated roles. Never start jobs on session startup. [Connect only required tools](references/integrations.md). If a chosen task needs a native Mac app, offer [desktop control](references/desktop.md) through Codex, Pi or Claude Code and set it up after explicit approval. Link the owner's agents to [one shared instructions file](references/integrations.md#shared-instructions). Report blockers and continue independent work.

For Codex on macOS with T3, check [three-minute question expiry](references/t3-question-expiry/README.md). This separate login job dismisses unanswered native async cards without sending answers or chat. Run the dry run first. Install only with explicit approval for this automation, never during inspection or snapshot. Revalidate after T3 upgrades.

## Verify before scheduling

- Check for placeholders and tracked private data. If authorized, verify a fresh session reads the workspace without starting work. Flag untested steps.
- On a disposable board, test exclusive claims, blocked work and persistence across restart. Never restart live services. Serialize single-writer boards explicitly.
- Simulate an unfinished worker, expired lease, missing artifact, duplicate deadline, held item and unanswered question. Reject duplicate dispatch, false completion and assumed approval. Verify one real artifact opens for the owner.
- Preview a decision-focused morning brief locally. Skip internal IDs and all-clear messages. Send nothing externally.

Explain [job frequency, host needs, notifications and usage](references/t3.md). Schedule only approved jobs, never for files-only requests. Reconcile existing resources by ID. Verify prompts, enabled states, local next runs, inbox and isolation. Track first-run verification and a week-one review on the board, not as extra jobs.

Report the inbox, verified results, blockers and pause steps. To undo, pause only new jobs, reconcile workers, remove owned pointers and restore scoped backups. Keep private records unless deletion is explicit.
