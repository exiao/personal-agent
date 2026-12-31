# Integrations

Start with one working agent and add a connection when a task needs it.

## Providers and machines

Check T3's provider catalog before delegating. Pi can direct, Codex Astra can implement and debug, Claude Opus can design and review, Gemini Neon can write and research, and Claude Sonnet can handle lookups. Use the owner's approved models, efforts and quotas, and ask before switching to a paid route. Use T3 to delegate, track and cancel workers. It wakes the director when one finishes.

When a worker is stuck on a technical problem, get one second opinion from a different model. The Pi preset includes DeepSeek V4.1 Flash Abliterated through AllModels for this. Share a small reproduction without private data and verify the answer. A second opinion never gets around a refusal, missing access or approval. Prefer isolated worktrees for code. Check permissions, branch and available disk before dispatch. Verify the same revision the worker reviewed.

Run schedules on a machine that stays awake and online. To use another machine, ask permission to link the environment in T3. Confirm checkout, read access, resources, task state and actual model availability on that machine. Keep one scheduler host and one authoritative register. Loopback on a remote worker is not the director's board. Never transfer the entire credential set. Reconcile old schedules and workers before moving execution.

For work that splits into independent parts, follow [Splitting up work](../templates/director/execute.md#splitting-up-work).

## Skills and Pi

Use an existing shared skills folder. Inspect current search paths before adding one. For Pi, the user settings `skills` array can include `~/.codex/skills` if that is the chosen source. Merge rather than overwrite, preserve explicit-only flags, and test discovery in a fresh session. Don't replace existing folders with symlinks without consent. Keep personal defaults and provider-specific instructions separate from this distributable skill.

Start with built-in tools. If catalog size is a measured problem, compare `pi-skill-lazy` with the baseline, including discovery of hidden eligible skills. Consider `pi-web-access` only for approved public searches, with cookies off and retrieval-only mode. Review source, pin versions and test in a disposable profile before global use. Measure task success, overhead and cost separately. Optional reading: [Pi packages](https://pi.dev/packages) and [Oppi research](https://huggingface.co/blog/harness-hub/introducing-oppi-a-pi-plugin-optimized-for-the-har).

## Mac desktop control

[Desktop control](desktop.md) hands off a step that needs a native Mac app. Codex works on an unlocked or locked Mac. Pi with CuaDriver and Claude Code work on an unlocked one. Set it up with the owner's explicit approval.

## Data and memory

Search the original conversations the owner has authorized when a past decision matters, in this order. Stop when you have the answer.

1. **This machine:** T3 threads through T3's own tools, then local Claude Code, Codex and Pi sessions.
2. **A private session archive** the owner has connected, such as Vectors, limited to their own sessions.
3. **Traces.com** uploads, if the owner is signed in.

Search for a phrase the owner typed. Read the turns around it and check for later corrections. Count a chat once when it appears in both T3 and a provider's files. Give workers the finding and a link, not the transcript. Keep collectors and uploads off unless the owner asks for them.

For each integration, check that it is configured, signed in, visible to the agent and able to do the intended task. Use OAuth or a secret store for credentials.

## Shared instructions

Keep one instructions file and link the others to it, so every client reads the same rules. For example, point `~/.pi/agent/AGENTS.md` at `~/.codex/AGENTS.md` and import that file from `~/.claude/CLAUDE.md`. Do the same for a shared routing guide. Get approval before replacing an existing file. Keep the shared file to rules every session needs and move detailed procedures into files that are read on demand.

## Fix pull requests

After explicit owner approval, record the repositories, base branches, CI expense, allowed notifications, review gates and expiry. Workers prepare isolated changes and Execute publishes the authorized fix branch or PR. Verify regression, exact diff and destination first. Check auto-deploy behavior. Merge under the owner's approval rules. Never push straight to the default branch. If an existing hold conflicts, stop until the owner resolves it.
