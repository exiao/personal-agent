# Local Codex question expiry

Dismiss unanswered native Codex async cards at 180 seconds without answering, posting chat, changing approvals or touching other drivers.

The user LaunchAgent runs Bun at login. Every five seconds it reads the pending rows from T3's SQLite projection in read-only mode and schedules the next check for the earliest deadline if sooner. It never updates SQLite. T3 owns its session records and cancellation writes. Up to three seconds before a deadline, it asks the installed T3 CLI for a one-minute headless session scoped to orchestration:operate. T3 does not offer a narrower dismissal scope. The token stays in process memory. The agent waits until the deadline, then rechecks the row and server and calls thread.user-input.dismiss over T3's loopback WebSocket. T3 checks pending status again. No answer, chat or stop fallback exists.

180 seconds is the earliest dispatch time. CLI startup, sleep, server downtime and retries can delay completion. On recovery, overdue pending cards are eligible. The agent fails closed outside T3 0.1.18 and loopback IPv4. After a T3 update verify the request shape, command, and server guard again before changing the version pin. Status goes to status.log without prompt content or tokens.

## Restore on macOS

From this folder run `python3 setup.py --dry-run`. Check the version, existing files and job before making changes. Only with permission for this login automation, run `bun test expire.test.js` and then `python3 setup.py --apply`. This affects all local T3 Codex async cards, including overdue ones. Both setup skills reuse the same job. If existing files differ, stop, review and back them up privately before a deliberate migration. Do not overwrite local edits. Never copy logs, live plists, databases or credentials into the preset.

Repeat the dry run and check for a running PID and no recent errors. Report installation separately from timing verification: use a disposable T3 instance and synthetic card for a timed test, never a real user question. Expect dismissal at or after 180 seconds, no answer or chat, and no effect on previously answered cards or approvals.

Run tests with `bun test` here. Check the agent with `launchctl print gui/$(id -u)/local.dot.t3-question-expiry`.

To remove the setup, run the following from the home directory.

```sh
launchctl bootout "gui/$(id -u)/local.dot.t3-question-expiry"
trash "$HOME/Library/LaunchAgents/local.dot.t3-question-expiry.plist"
trash "$HOME/.local/share/t3-question-expiry"
```

Removing the agent leaves T3 running. Previously dismissed cards retain their native resolved state with decision cancel and no answers.
