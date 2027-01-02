# Provider setup

Work from the skill root. Follow only the requested section. Honor explicit overrides. Never print credentials. Report saved changes separately from what running clients use. Don't restart clients.

For Pi and Claude restores, review the script's `--dry-run` first. For inspection, stop there. Otherwise repeat without the flag, then rerun the preview to check for drift. Both scripts back up changed files. A snapshot replaces saved preferences, not live settings. Never run snapshot scripts for an inspection.

## Pi

Run `python3 scripts/apply_pi.py --dry-run`. The target is `$PI_CODING_AGENT_DIR` or `~/.pi/agent`. Existing endpoints and credentials stay local. Check proxy ports and report missing sign-ins. Set up OpenCodex, Hermes, T3 and shared skills separately. Sign in to AllModels in Pi to use the second-opinion model.

After restore, use a trusted directory. Starting Pi resolves npm dependencies. Verify `pi list` shows `pi-skill-lazy@0.5.3` or the local lazy package **filtered** `pi-cc-compaction@0.3.1` and `./dot-packages/codex-compact`. Keep it filtered. `codex-compaction.ts` loads it once and overrides a private method. `pi-ask-user@0.19.0` adds question cards, and `ask-timeout.ts` closes unanswered ones after three minutes. Keep both packages at these versions and rerun the checks below before upgrading.

```sh
agent=${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}
printf '%s\n' '{"type":"prompt","message":"/check-idle"}' | pi --mode rpc --no-session -e "$agent/check-idle.ts"
```

Require `idle checks passed`. At 100K tokens, idle timers count from the last request. OpenCodex GPT uses 22m30s and a 500K threshold. Main Opus 5.6 sessions use 45m and automatic thresholds. Unknown T3 roles fall back to ordinary caching.

**GPT models through OpenCodex** use Codex's own compaction. It replaces older messages with an encrypted checkpoint and keeps recent ones word for word. Pi prepares it in the background from about 427K tokens and compacts at 500K, or after 22m30s idle. Moving a compacted chat to another model makes one extra GPT call to write a readable summary. The restore script installs `@narumitw/pi-codex-compact@0.57.5` in `dot-packages/codex-compact` with [our patch](codex-compact.patch), which lets OpenCodex requests read the prompt cache. Settings are in `pi-codex-compact.json`. To go back, first move each compacted GPT chat to another model, send a message and run `/compact`, which turns its checkpoint into a readable summary. Then remove `"api": "openai-responses"` from the OpenCodex models in `models.json`.

**Other models** use `pi-cc-compaction`. Near the limit, `codex-compaction.ts` prepares a summary from the prompt cache while the agent keeps working. It starts 75K tokens before the limit, or 15% before on smaller limits. Pi uses that summary when it compacts and keeps every later message word for word. If the summary is still running, Pi waits for it. If it fails or no longer fits, Pi runs its normal cached compaction. If earlier messages were edited or removed, Pi summarizes the edited chat instead. `/compact` with your own instructions always writes a fresh summary. In Pi threads this replaces T3's own background summary. Run `/reload` in open sessions to pick it up.

Use Node with `node:sqlite` for role detection.

### Pi snapshot

Review the live Pi agent directory's `extensions/{ask-timeout,codex-compaction,opus-cache}.ts` and `check-idle.ts` before copying to `references/pi/`. To change the Codex compaction package, update its version, hash and patch in `apply_pi.py` and `references/codex-compact.patch`. Update settings and model templates selectively. Keep filtered, pinned npm sources, public or loopback endpoints and environment placeholders. Never copy live `models.json`, auth, sessions or databases. Keep `skill-lazy.json` under `~/.config/setup-personal-agent/` for private transfer and automatic merge. Check for secrets, local paths and commands. Test restore with a temporary `PI_CODING_AGENT_DIR`.

## Claude Code

- `claude snapshot`: run `python3 scripts/snapshot_claude.py` on the source machine. Review changes, including removed agents, commands and hooks. Transfer `~/.config/setup-personal-agent/claude/` privately. The script redacts MCP headers and environment values only. Check settings, scripts and URLs for secrets. Never commit the snapshot.
- `claude`: review the private snapshot, especially executable files. If missing, stop. Run `python3 scripts/apply_claude.py --dry-run`. Snapshot scalars win, objects merge and lists combine. Matching files are replaced. Local-only files and existing MCP servers stay. Report missing keys and use `/mcp` or service sign-in.

Verify model, effort, question timeout, output style, cache TTL, environment, permission mode, hooks and status line against the snapshot. Check in a new session. Project config, skills and login state are separate.

## Codex

For Codex on macOS with T3, check [three-minute question expiry](t3-question-expiry/README.md). This separate login job dismisses unanswered native async cards without sending answers or chat. Run the dry run first. Provider-only restore reports status only. Install separately only with explicit approval for this automation, never during inspection or snapshot. Revalidate after T3 upgrades.

Read `$CODEX_HOME/config.toml` or `~/.codex/config.toml` afresh. Stop on malformed TOML. For inspection, compare in memory only. Preserve model selection, output limits, comments, credentials, profiles, projects, MCP servers and unrelated settings. Flag conflicting overrides.

Merge these defaults without duplicate tables. Put root keys first. Omit the root compaction limit for OpenCodex with Muse.

```toml
model_context_window = 1000000
model_auto_compact_token_limit = 500000
service_tier = "default"
model_reasoning_effort = "medium"

[agents]
max_concurrent_threads_per_session = 32

[features]
computer_use = true
memories = true

[memories]
generate_memories = true
use_memories = true
```

Remove `features.context_management.experimental_mode` and its table if empty. Muse needs summary compaction. Validate the parsed candidate against the intended changes. Recheck the original for concurrent edits. Back up before writing, skip unchanged files and reread to verify. Never log out, lock config, modify app code or install a watcher.

### OpenCodex with Muse

During inspection, report differences only. Do not run `ocx config set` or `ocx sync`.

1. Remove the root compaction limit. Discover GPT-6 family IDs from the live catalog, `providers.openai.models` and both budget maps. Match prefixed slugs to upstream IDs.
2. Merge 1M into `providers.openai.modelContextWindows` and 500K into `providers.openai.modelAutoCompactTokenLimits` for each GPT target, including Sol. Set `meta/muse-spark-1.3` to 800K in `providers.openrouter.modelAutoCompactTokenLimits`. Preserve other entries. Validate each full JSON map before `ocx config set`. Never put dotted model IDs in the key path.
3. On restore only, run `ocx sync`. Recheck the root window and service tier. Restore requested values if reset. Compare saved maps with each catalog row's `context_window` and `auto_compact_token_limit`. Report missing rows and actual caps, including 872K where applicable. Active servers may need a restart and new task.
4. For stale proxy budgets, compare persisted and live values before using the validated live editor. Preserve unrelated fields and review stale-baseline rejections. If native GPT rows still retain 400K, back up the catalog and `models_cache.json`. Raise only affected rows to 500K, resync and verify again.
