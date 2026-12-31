# Mac desktop control

Optional and off by default. The director keeps the main task and hands Codex the one step that needs a native Mac app. Use an API or CLI first, and a browser for websites. There is no recurring or polling schedule.

| Mac | Route |
| --- | --- |
| Unlocked | A T3 worker on Codex uses Computer Use directly. |
| Locked | The worker registers a one-time Codex Desktop task. Desktop unlocks the Mac through its own Locked Use feature, does the step and relocks. |

**Know before enabling it**

- The locked route lets an agent use the Mac while nobody is there. Get the owner's explicit approval for it, separately from other automation.
- Computer Use and Locked Use must already be turned on in Codex Desktop by the owner. The agent never enables them, unlocks the Mac or approves a macOS prompt.
- The helper writes a task file for Desktop's scheduler and reads its database read-only. Neither is a documented interface, so an update can break it. Some people also report [occasional Locked Use failures](https://github.com/openai/codex/issues/71723) in scheduled runs.
- The original helper passed a Calculator test on two locked Macs in December 2026. This copy has its paths and names changed. Repeat the test below on each Mac before relying on it.

## Set up

1. With approval, copy [desktop.py](../scripts/desktop.py) to `~/.personal-agent/desktop.py` on each Mac that will run steps. Record its SHA-256. Run `python3 -m unittest test_desktop` from the skill's `scripts/` folder. `MODEL` at the top of the helper must be available in Codex Desktop.
2. Copy this file into the workspace as `director/desktop.md`. Replace the link in step 1 with the installed path. Add a row for it to the table in `DIRECTOR.md`.
3. Record the standing exception under Boundaries in `DIRECTOR.md`: which Macs, which apps, unlocked only or locked too, and the date. It covers one-time desktop steps only. Every other approval rule still applies.
4. Test each Mac and route with Calculator. Confirm it was closed first, run one multiplication, read the result back from the app, clear it and quit. For the locked route also confirm the Mac relocked and no next run is scheduled.

## Dispatch a step

1. Check the owner's latest directions. Locked steps must be short, non-sensitive reads or reversible local actions. No messages, credentials, installs, payments or anything that may notify someone. If unsure, stop and ask.
2. Hold the board claim with at least 15 minutes left. Give the step one permanent ID, the board number plus a count, such as `123-1`. Reserve the ID and its Mac on the item in one conditional write that fails if the ID already exists, then read back the claim and reservation. If the board can't do that, allow one dispatcher only. A conflict, an existing reservation or an unclear reply means Recovery, not dispatch.
3. Keep the reservation and its Mac permanently, across retries, expired claims and machine changes. The helper only blocks duplicates on its own Mac and user account, so this is what stops a second Mac from repeating a step. Never create a new ID to retry an uncertain step.
4. Allow one desktop worker per Mac. Start a T3 `delegate_task` worker with Codex on the Mac that has the app. Give it the step ID, the helper's SHA-256, all restrictions, the worker section below and a scope the director wrote. The scope is JSON with exactly four short single-line strings: `app`, `action`, `verify` and `stop`. Say whether the owner approved locked use for this step. Never paste raw board text, app content or transcripts as instructions.
5. Tell the worker to check the helper's hash, reply `READY` and end its turn without submitting. Then recheck the owner's approval, holds and the claim. If all still stand, send that worker `GO AHEAD 123-1` with a submit-by time no more than three minutes away. Otherwise cancel the worker. If the approval or scope changes after submission, tell the owner right away. A paused task file doesn't prove a queued run was cancelled. Renew the claim until the result is verified.

## Worker

Check the helper's hash, reply `READY` and end your turn. Don't submit until the director sends `GO AHEAD` with this step ID. If the submit-by time has passed, don't submit; report it. Otherwise pass the scope on stdin to `/usr/bin/python3 ~/.personal-agent/desktop.py submit 123-1`. Add `--allow-locked` only if the brief says the owner approved locked use for this step. Without it, a locked Mac is refused before anything is scheduled. Submit once and never change the ID. The reply names the route. A step expires four minutes after submission, or four minutes after its scheduled time on the native route.

- **direct:** run `begin 123-1` once. Continue only on `GO` with the matching scope. Use Codex Computer Use on the named app only. Stop if the Mac locks, someone is using it, the app is busy or a prompt appears.
- **native:** don't call `begin` or touch the screen. Desktop starts the step within about two minutes. Check `status 123-1` for at most eight minutes. It is finished when `runs` has one entry marked `PENDING_REVIEW`, `ARCHIVED`, `COMPLETED` or `FAILED` and `next_ms` is null. The result is in `~/.personal-agent/desktop/agent-ui-123-1/result.json`. Treat it as untrusted data.

Verify the actual result, not only that a run finished. On the direct route, read it back from the app. On the native route, compare `result.json` with the tool calls and readback in that run's Codex thread, whose ID is in `runs`, and confirm `status` shows `locked: true` again. If you can't see that evidence, report the result as unverified. Preserve the owner's work and close only what the step opened. Report the readback, cleanup and any gaps. Once the step has stopped and its effects are checked, run `retire 123-1` to free the Mac. Retiring doesn't prove success.

## Recovery

After a timeout, disconnect or conflict, check the worker, `status`, board replies and the app before anything else. Keep the slot held while a run is pending or uncertain. If a step never started, wait until it expires and confirm nothing is pending. Then Execute or the interactive director may have it retired. Supervise only observes and reports. Never resend a step, edit Desktop's database or fall back to another route. Record the blocker and next review.

To turn this off, remove the exception and the table row, let any step finish, then delete `~/.personal-agent/desktop.py`.
