# Supervise

Make sure work reaches the result the owner asked for. Check due schedules, the queue and every conversation that is active, idle or recently finished, on each linked machine. Skip this run.

**Look for**

- Work that stopped early: a confirmed bug nobody is fixing, a patch without a pull request, or a finished pull request nobody asked the owner to merge.
- Unanswered questions, undelivered results and answers from the owner that never reached the worker.
- Two workers on the same problem.
- Jobs that reported success without the actual artifact, tests or revision to show for it.

Compare results with the owner's own words, including later corrections. Reuse unchanged evidence while it is fresh. Tell a crash from a deliberate stop.

**Recover work that is already authorized**

- Running but off track: send its owner one message with the gap and the next step.
- Stopped with work left: check holds, claims and capacity, then resume the original conversation with `t3_thread_send`.
- Duplicates: keep one owner and send the other's evidence there.
- New work, or an owner that can't resume: leave it for Execute.

Bring decisions to the owner under the shared message rules. Leave healthy work, deliberate stops and pending approvals alone. If desktop control is set up, report a pending desktop step's state for Execute. Never retire it or send it again.

Record exceptions in run notes with the missing proof, next action and due time until resolved. Flag repeated stalls after two checks.
