# Personal Agent

Turn the coding agent you already use into a personal director. Give it goals in one chat. It delegates the work, checks the results, remembers your decisions and sends you one briefing each morning.

## Get started

Paste this into T3 Code, Pi, Codex or Claude Code:

> Read https://github.com/exiao/personal-agent and install the setup-personal-agent skill for my agent. Ask about my priorities, time zone and approval limits. Show me a sample morning briefing before enabling any automation.

Or [download the ZIP](https://github.com/exiao/personal-agent/archive/refs/heads/main.zip) and follow the [installation steps](setup-personal-agent/README.md).

## What it does

| Job | Schedule | Purpose |
| --- | --- | --- |
| Supervise | Hourly | Find work that stopped early and get it moving again. |
| Execute | Every three hours | Advance your priorities, delegate work and verify results. |
| Remember | 1:30 AM | Keep your preferences and past decisions easy to find. |
| Review | 3:00 AM | Catch pull requests and decisions that were missed. |
| Brief | 9:30 AM | Bring you decisions, finished work and today's priorities. |

- **One inbox.** Decisions and finished work come to a single chat. Job threads close themselves when they finish.
- **Same-day pull requests.** You're asked to merge as soon as reviews and checks pass.
- **Memory you can trace.** The agent searches your original conversations and links to where you made a decision.
- **Mac apps.** It can hand a step to Codex, Pi or Claude Code when a task needs a native app. [Set up desktop control](setup-personal-agent/references/desktop.md).

Choose from [23 example responsibilities](setup-personal-agent/references/responsibilities.md) or write your own. Start with one or two. The [director template](setup-personal-agent/templates/DIRECTOR.md) holds the shared rules, with one short file per job. It starts with private drafts and offline tests, and you decide what else it can do.

## Set up one provider

Use the same skill to configure Pi, Codex or Claude Code by itself. Run `$setup-personal-agent pi --dry-run` to preview the changes, then `$setup-personal-agent pi` to apply them. Replace `pi` with `codex` for the Codex preset.

To copy your Claude Code setup to another machine, run `/setup-personal-agent claude snapshot` on the first one. Move `~/.config/setup-personal-agent/claude/` across privately, then run `/setup-personal-agent claude` on the second. [Provider setup](setup-personal-agent/references/providers.md).

## Clear your open threads

[closeout-threads](closeout-threads/SKILL.md) is a separate skill for T3 Code. It reads every open conversation, moves unfinished work forward and closes the ones that are done. Install the `closeout-threads` folder the same way, then run `$closeout-threads`.

[T3 Code setup](setup-personal-agent/references/t3.md) · [Integrations](setup-personal-agent/references/integrations.md)
