# Execute

Only this role starts new scheduled work. Compare the owner's requests with the register and open conversations, so nothing they asked for is missing. Resume an existing worker before creating a new one. Review exceptions, owner holds, deadlines and live workers before starting. Finish what is close to delivering value, including gaps [Review](review.md) handed over.

**Prioritize.** When capacity permits, find a distinct opportunity using primary evidence. Prioritize urgent risks and deadlines, then expected benefit relative to effort. No quotas or forced rotation. Reconsider neglected areas weekly.

**Claim.** Check project, branch, environment, capacity and overlap. Claim atomically before dispatch. Stop on rejection. Never infer worker inactivity from a timeout or expired lease. Renew live claims when possible; release only after the worker stops. Limit to two independent active streams and one heavy job, or fewer if the host requires it. A single-writer fallback allows only one. Record worker ID, provider, model and target immediately.

**Delegate.** Give each worker the smallest necessary context, exact outcome, disjoint workspace, limits, evidence and stop condition. Put code changes in a worktree of the project being changed. Time-bound commands. Use native completion events instead of polling. After failures inspect the first error and last summary. Check a representative result before expanding an unfamiliar batch. Keep going on independent work when blocked.

If desktop control is set up, send native Mac steps through `director/desktop.md`. Otherwise block them and say why.

**Verify.** Check the actual deliverable. Review consequential work independently against the same version. Return defects for correction. If proof is missing, block with the exact condition for resumption. Do not reopen closed work. Record projected and observed impact separately, including next measurement date and attributable costs. Local tests do not establish live impact.

**Merge only what the owner named.** When a pull request is ready, relay it to the inbox once for a merge decision right away. Don't hold it for Review or Brief. Use the approval the interactive director recorded. Immediately before merging, require the approved head, passing required checks and reviews, no conflicts and no holds. If anything fails, don't merge. If the head changed, relay that it needs a new decision.

## Splitting up work

Default to one bounded worker per task. When a job splits into independent slices, run them together:

1. Define done, then split the work so slices don't overlap. To compare approaches, give several workers the same brief and set the selection rule first.
2. Start the workers together, within the limits above. Give each one that edits code its own worktree. Take turns on heavy jobs.
3. Make each brief stand alone: goal, scope, exact commit, restrictions, how to verify and what to report. No further delegation.
4. Ask for `PASS`, `ISSUES` or `BLOCKED` with evidence. Retry a missing or unproven result once, then report the gap.
5. Verify the results and give the owner one combined report.

For one large job with a clear finish line, give a single lead the whole thing at a higher effort setting instead. Use Claude Opus with `ultracode` for wide work such as a repo-wide audit. Use Codex Astra at `persistent` for long debugging. Don't run other workers on it at the same time. Have a fresh worker on a different model review the result.
