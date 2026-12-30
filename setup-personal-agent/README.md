# Set up your personal agent

Give your AI assistant a private inbox, a work queue and a daily briefing. It can propose work, delegate it and check the result. You choose the scope and approve any recurring activity. Nothing runs when you unzip this folder.

## Start here

1. Extract the ZIP. Keep `setup-personal-agent/` together, including its `references` and `templates` folders.
2. Copy the folder into your agent's skills directory. Common locations are `~/.pi/agent/skills/`, `~/.codex/skills/`, `~/.agents/skills/` and `~/.claude/skills/`. Use one path your agent already scans. Don't overwrite an existing copy.
3. Start a fresh session in a private workspace. In Pi use `/skill:setup-personal-agent`, in Codex `$setup-personal-agent`, or in Claude Code `/setup-personal-agent`. If your client doesn't support skills, ask it to read the included `SKILL.md` and follow the linked files.

Try this first:

> Help me set up a personal agent. Ask about my goals, time zone and approval limits. Start with a preview of the four jobs and a sample morning briefing. Don't schedule anything until I approve.

T3 Code provides the scheduling and delegation features in this guide. Without them, use the playbook manually. The skill doesn't include a hosted service, accounts, API keys or private work history. The defaults allow local drafts and tests, not external actions. Review the instructions before granting access.
