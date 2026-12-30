---
name: setup-personal-agent
description: Set up or audit a persistent personal director in T3 Code with Pi or another provider, one private inbox, a local task board, delegated work, memory, and four scheduled jobs. Also restore or inspect Pi, Codex and Claude Code presets. Use for explicit setup or migration requests, not ordinary work or recurring runs.
disable-model-invocation: true
---

# Set up a personal agent

Give the owner one place to ask for outcomes, review finished work and make decisions. Use the host's existing tools. This skill configures the director; it is not a daemon or a replacement system prompt.

## Choose the scope

For `pi`, `codex`, `claude` or a provider snapshot, follow only the requested section of [provider setup](references/providers.md) and stop. `--dry-run`, check and inspect are read-only. An explicit restore authorizes only that provider's configuration, not schedules, account changes or unrelated installs. For a bare invocation, proceed with director discovery below. Never apply global presets implicitly.

## 1. Discover before changing anything

Read the existing project and provider instructions. Inventory the intended machine, T3 projects, current thread, available providers, installed skills, existing board and schedules. Check for overlapping work in other schedulers only if authorized. Don't open secrets or unrelated conversations. An audit stops at findings.

For setup, propose defaults together and confirm missing choices in one short exchange:

- Name, private project or folder, inbox, timezone and first three outcomes. Pick relevant items from [the responsibilities menu](references/responsibilities.md). Don't assume the owner runs a business.
- Allowed projects, non-notifying data sources, excluded folders, approved providers and subscription limits. Start with local drafts and offline tests only. Ask before changing global defaults, installing software, migrating personal data or enabling recurring work.
- Offer the four jobs in [the T3 guide](references/t3.md). Explain expected run volume, host availability, notifications and provider usage. If the user only wants files, create no schedules.

## 2. Create the smallest working setup

1. Use a private workspace the owner controls. Reuse an existing project and inbox when possible. Suggested names: Personal Agent and Director. Don't move a checkout to rename a project. Keep source and settings out of public repositories. Save a private rollback copy before modifying existing files.
2. Copy [the director template](templates/DIRECTOR.md) into the workspace as `DIRECTOR.md`. Fill every configuration field with the owner's choices. Append only the selected responsibilities with project, evidence source, expected output and review timing. Remove unused examples. Keep a private `.agent/` directory for `preferences.md`, `memory.md`, `runs/`, `artifacts/` and `archive/`. Ignore it in Git before writing personal data. Keep the installation folder generic.
3. Select **one** local work register. Prefer an existing maintained system with exclusive claims; see the T3 guide for local Vercel Board. Record the tested access method, not a credential. Migrate only confirmed unfinished work. Preserve holds, evidence, dates and dependencies. Never import permissions. Reconcile totals and sample the resulting records before retiring anything. Do not disable legacy systems without approval.
4. For session continuity, add a short pointer in the chosen project's supported instructions. For an explicitly requested global default, adapt that pointer to each authorized provider's user instructions. Don't replace unrelated rules. Example:

   > In top-level interactive sessions, act as my director. For personal work consult `<absolute private workspace>/DIRECTOR.md` and relevant preferences. Preserve the current project and delegated roles. Never start a scheduled run on session startup.

5. Connect only what a selected objective needs. Follow [integration and delegation guidance](references/integrations.md). If any dependency is missing, identify the specific blocked feature and continue safe independent work. No custom scheduler, proxy, memory database or extension is required.
6. Run the checks below. If authorized, configure jobs with [the four prompts](references/t3.md). Re-running setup reconciles the same resources by ID. Do not create duplicate threads, jobs, instruction blocks or work items.

## 3. Prove it works

- Verify the rendered playbook has no placeholders, personal data hasn't entered tracked files, and a fresh authorized session can read the right workspace without starting work. If a fresh session isn't available, say so.
- In a disposable local board, check that only one claimant wins, blocked work stays blocked and a completed item survives restart. Never restart a live service to test it. With a single-writer fallback, require explicit serialization instead of claiming atomicity.
- With synthetic input, simulate an unfinished worker, an expired lease, a success without an artifact, a duplicate deadline and a held item. Expect no duplicate dispatch or false completion. Verify a valid result against its actual artifact. Confirm the owner can open it.
- Preview the morning brief locally. A useful example: “Checkout fails on expired cards. The patch passes the regression test. I recommend staging it before Friday's promotion.” Reject internal task numbers and all-clear messages. Don't test by sending anything externally.
- Read back job IDs, prompts, enabled state, next runs in local time, inbox binding and background isolation where available. A registration is not a completed run. Record first-run verification and a week-one usefulness review in the register, not as new jobs.

Finish with the inbox, verified features, blockers and how to pause. For rollback, pause only jobs created here, reconcile active workers, remove only owned instruction pointers and revert settings from the scoped backup. Retain private records unless the owner explicitly requests deletion.
