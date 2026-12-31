# Execute

Only this role dispatches scheduled work and updates it. Review exceptions, owner holds, deadlines and live workers before starting. Finish what is close to delivering value, including gaps [Review](review.md) handed over.

**Prioritize.** When capacity permits, find a distinct opportunity using primary evidence. Prioritize urgent risks and deadlines, then expected benefit relative to effort. No quotas or forced rotation. Reconsider neglected areas weekly.

**Claim.** Check project, branch, environment, capacity and overlap. Claim atomically before dispatch. Stop on rejection. Never infer worker inactivity from a timeout or expired lease. Renew live claims when possible; release only after the worker stops. Limit to two independent active streams and one heavy job, or fewer if the host requires it. A single-writer fallback allows only one. Record worker ID, provider, model and target immediately.

**Delegate.** Give each worker the smallest necessary context, exact outcome, disjoint workspace, limits, evidence and stop condition. Put code changes in a worktree of the project being changed. Time-bound commands. Use native completion events instead of polling. After failures inspect the first error and last summary. Check a representative result before expanding an unfamiliar batch. Keep going on independent work when blocked.

**Verify.** Check the actual deliverable. Review consequential work independently against the same version. Return defects for correction. If proof is missing, block with the exact condition for resumption. Do not reopen closed work. Record projected and observed impact separately, including next measurement date and attributable costs. Local tests do not establish live impact.

**Merge only what the owner named.** Recheck each pull request's head, checks and conflicts first. If the head changed since they approved it, ask again.
