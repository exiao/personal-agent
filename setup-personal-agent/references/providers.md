# Provider setup

Paths below are relative to the skill root. Run only the requested section.

## Pi

`$setup-personal-agent pi` restores `references/pi/` to `$PI_CODING_AGENT_DIR` or `~/.pi/agent`. Tested with Pi 1.12.0, Node 26 and npm. Use Node with `node:sqlite` for T3 role detection.

1. Run `python3 <skill-dir>/scripts/apply_pi.py --dry-run`. For inspection stop here. Otherwise run without `--dry-run`. It backs up changed files, merges models by provider/ID, preserves existing endpoints and credentials, and restores the two custom extensions. Never copy auth.json, sessions, databases or proxy credentials.
2. Start a fresh Pi process in a trusted directory to resolve the pinned npm packages. Verify `pi list` shows `pi-skill-lazy@0.5.3` (or the existing local lazy package) and `pi-cc-compaction@0.3.1` **filtered**. Filtering is intentional: `extensions/codex-compaction.ts` loads the npm entry once with the 30-minute exception. No local fork. Don't unfilter or upgrade without testing its private planner hook.
3. Set `agent=${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}` and run `printf '%s\n' '{"type":"prompt","message":"/check-idle"}' | pi --mode rpc --no-session -e "$agent/check-idle.ts"` in a fresh process. Require `idle checks passed`. Re-run the dry run and report drift. GPT: 500K threshold, 22m30s idle. Opus 5.6: automatic threshold, 45m idle for main sessions only. Both require 100K for idle compaction. Timers are measured from the last request; proxy TTLs are estimates. Restart existing sessions only on request.
4. Report missing prerequisites separately. Install/configure OpenCodex and Hermes proxies separately, check local ports against models.json, and configure the indicated provider environment variables or Pi auth locally. Do not print secret values. Shared `~/.codex/skills`, T3, Dot instructions and logins are not bundled. Without T3 lineage data a T3 session falls back to ordinary Opus caching.

**Pi snapshot refresh:** Copy only `extensions/{codex-compaction,opus-cache}.ts` and `check-idle.ts` after review. Keep the personal `skill-lazy.json` in `~/.config/setup-personal-agent/` and transfer it privately; restore merges it automatically. Update the portable settings and model templates selectively: preserve the filtered npm declaration, replace local package paths with reviewed pinned npm equivalents, keep only public or loopback endpoints and `${PI_…_API_KEY}` placeholders. Never copy live models.json wholesale. Review for secrets, machine paths and unexpected commands; verify an isolated restore with a temporary `PI_CODING_AGENT_DIR` before finishing.

## Claude Code

The private snapshot is not bundled. Use `~/.config/setup-personal-agent/claude/` outside the checkout. Transfer it privately between machines and review scripts before restoring. It contains: `settings.json`, `settings.local.json`, `CLAUDE.md`, `statusline.sh`, `agents/`, `commands/`, `hooks/`, and `mcp-servers.json` (global MCP servers from `~/.claude.json`, header and env values redacted).

### Apply (restore onto a machine)

1. Run `python3 <skill-dir>/scripts/apply_claude.py --dry-run` and read the planned changes.
2. Run it without `--dry-run`. Rules:
   - `settings.json`, `settings.local.json`: deep merge. Snapshot scalars win, objects merge, lists union, keys only on this machine survive.
   - `CLAUDE.md`, `statusline.sh`, agents, commands, hooks: install missing files, replace differing ones. Files that exist only on this machine are kept.
   - MCP servers: add servers the machine lacks; never change existing ones. Redacted keys are left out and listed as "needs a key or sign-in"; tell the user which, and that `/mcp` or the service's own setup restores them.
   - Every changed file is backed up to `<file>.bak-<timestamp>` first; a run with nothing to change writes nothing.
3. Re-read `~/.claude/settings.json` and verify `model`, `effortLevel`, `askUserQuestionTimeout`, `outputStyle`, `promptCacheTtl`, `env`, `permissions.defaultMode`, `hooks` and `statusLine`. Report what changed.
4. Settings, agents and CLAUDE.md load in new sessions; running sessions keep their old values.

### Snapshot (save this machine's setup into the skill)

When the owner says to update, save or refresh the preset, or changes a setting he wants everywhere, run `python3 <skill-dir>/scripts/snapshot_claude.py`. It copies the live files over the snapshot, removes snapshot agents/commands/hooks deleted locally, redacts MCP header and env values, and prints what changed. Review the printed list, then scan the private snapshot for anything that looks like a credential before finishing. Never hand-edit a secret into the snapshot.

Not covered: per-project `.claude/` settings, per-project MCP servers in `~/.claude.json`, account and OAuth state, and skills. `askUserQuestionTimeout` is read only from user or managed settings; allowed values are `60s`, `5m`, `10m`, `never`.

## Codex

Apply this personal preset to `$CODEX_HOME/config.toml`, falling back to `~/.codex/config.toml` when `CODEX_HOME` is unset. These are optional defaults, not requirements.

### Preset

The first four keys belong at the TOML root, before any section header. Merge the remaining keys into their corresponding tables; do not append duplicate tables.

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

### OpenCodex per-model compaction

When OpenCodex supplies the model catalog and Muse is enabled, use its per-model budgets instead of the root `model_auto_compact_token_limit` above. A root override applies to Muse too and defeats the separate 800K budget.

- Discover all configured GPT-6 and GPT-6.1 IDs from the live catalog, `providers.openai.models`, and both OpenAI budget maps; do not rely on a fixed model list. Merge `1000000` for each target into `providers.openai.modelContextWindows` and `500000` into `providers.openai.modelAutoCompactTokenLimits`. Preserve entries for other model families. A prior Sol-specific context override must also be raised to 1M; changing only compaction leaves the context cap too small.
- Merge `800000` for the upstream ID `meta/muse-spark-1.3` into `providers.openrouter.modelAutoCompactTokenLimits`. Preserve other map entries.
- Read and merge each complete context and compaction map, then pass it as JSON to a validated `ocx config set` operation on the map path, such as `providers.openai.modelAutoCompactTokenLimits`. Preserve existing entries. Do not append a model ID to the command's dot path: IDs containing periods, such as `gpt-6.1-sol`, are split into path segments.
- Run `ocx sync`, then re-read the saved budget maps and generated catalog. Verify the requested 1M context and 500K compaction maps, then check actual catalog `context_window` and `auto_compact_token_limit` for every targeted GPT model. Native GPT-6 and GPT-6.1 may be capped at 872K by OpenCodex; report that actual cap rather than claiming 1M runtime support, matching upstream IDs to catalog slugs when providers add prefixes. Report missing models or mismatches. Budgets are capped by each model's supported context, so smaller models may compact below 500K; report the actual threshold and context cap.
- Report saved settings separately from running-client adoption. If sync reports active app servers, explain that a client restart and new task may be needed to load the updated catalog; do not claim existing tasks adopted the change.
- Remove the root `model_auto_compact_token_limit` from Codex config in this mode. If OpenCodex is absent, keep the ordinary 500K root default above.
- OpenCodex sync can remove root `model_context_window` and reset service tier. Restore and verify the requested 1M root value and any explicitly preserved service-tier choice after syncing. Do not restart active clients automatically.
- Local `ocx config set` does not update the serving proxy. If sync uses stale budgets, use the validated live provider editor with a current persisted public baseline and preserve every unrelated provider field. A stale-baseline rejection requires reviewing persisted versus live differences before resubmitting.
- Sync preserves lower compaction thresholds in retained native rows. If a requested increase remains at 400K despite correct maps, back up the catalog and `models_cache.json`, raise only the targeted native rows' `auto_compact_token_limit` to 500K, sync again, and verify the increase survives. Preserve all other row metadata and model settings.

### Apply and verify

1. Read and parse the current TOML. Preserve the selected model, credentials, providers, projects, MCP servers, comments, and every unrelated setting. If the file is malformed, diagnose it before writing.
2. Build the change in memory or a temporary file using a formatting-preserving TOML editor when available. Otherwise use narrow section-aware edits and verify the complete parsed result. Remove `experimental_mode` from `[features.context_management]`; remove the table if empty, preserving any other keys. Do not enable experimental context management: routed Muse tasks must use summary compaction rather than native history retrieval.
3. Check that the parsed candidate equals the original configuration with only the applicable preset values merged in, the experimental context-management opt-in removed, and the root compaction override removed when using per-model budgets. Re-read the original before saving to avoid overwriting concurrent edits. Back up an existing file before changing it. If all values already match, report that without rewriting it.
4. Save and re-read the target. Verify each preset value and that unrelated settings survived. Report the actual path and any failures without printing secrets.

An invocation to apply or restore the preset authorizes this config edit; do not ask for redundant confirmation. A request merely to inspect or explain the preset is read-only. Explicit user overrides take precedence over this preset.

### Scope and limits

- Apply global defaults. Do not rewrite separate profile files, project overrides, or existing task settings unless requested; flag a discovered override that would prevent the requested behavior.
- Here, 1M means the input context window, not the maximum generated answer length. Do not change output-token limits without a separate request.
- A saved 1M budget cannot expand a model's actual supported context or service-side limits. File verification does not prove the running task adopted the settings.
- Check both window and compaction limits on every invocation; do not rely on earlier success.
- Do not log out, restart the app, lock the config file, modify installed app code, or install a watcher as part of this preset. If needed, tell the user to restart the client and open a new task to load saved defaults.
