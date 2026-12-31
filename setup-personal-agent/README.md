# Set up your personal agent

Give your AI assistant a private inbox, a work queue and a daily briefing. You choose what it works on and approve each schedule.

1. Extract the ZIP and keep the `setup-personal-agent/` folder together.
2. Copy that folder into your agent's skills directory. Common locations are `~/.pi/agent/skills/`, `~/.codex/skills/`, `~/.agents/skills/` and `~/.claude/skills/`. Use one path your agent already scans.
3. Start a fresh session in a private workspace. In Pi use `/skill:setup-personal-agent`, in Codex `$setup-personal-agent`, or in Claude Code `/setup-personal-agent`. In another client, ask it to read the included `SKILL.md`.

Try this first:

> Help me set up a personal agent. Ask about my goals, time zone and approval limits. Start with a preview of the five jobs and a sample morning briefing. Don't schedule anything until I approve.

T3 Code runs the schedules and delegation. In other clients, start each job yourself with the same playbook.
