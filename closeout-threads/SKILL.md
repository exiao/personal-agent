---
name: closeout-threads
description: Close finished T3 conversations and move unfinished ones forward. Use only for an explicit sweep of open threads, not a question about one thread or a scheduled run.
disable-model-invocation: true
---

# Close out threads

Work through every open top-level T3 conversation on the linked machines, or only the ones the owner names. With `preview`, `list only` or a request for advice, report and stop.

1. **List.** Read the owner's current request and project rules. Use `t3_environment_links`, then page through `t3_thread_list` on each machine with `allProjects: true, settled: false, includeSubagents: false`. Save the list before changing anything. Call `list_scheduled_tasks` with the `environmentId` and `projectId` of every project in that list, and mark the threads that belong to jobs. If a project's jobs can't be read, leave its threads alone. Report a machine you can't reach as a gap.
2. **Read.** Open each conversation with `t3_thread_read`. Find the owner's latest request and corrections, the actual result, and anything promised, queued or waiting for approval. Check the task board and any newer thread on the same work. A finished turn isn't proof that the work is finished.
3. **Leave alone.** Skip this conversation, the owner's inbox, job threads, live work, snoozed threads and pending approvals. Respect deliberate stops.
4. **Move unfinished work forward.** Decide reversible details yourself. Resume the original conversation with `t3_thread_send`, `mode: auto` and a stable `clientRequestId`. Write one or two sentences like a teammate, for example: “Please check how checkout handles an expired card. Send me the test result, but don't change production.” Keep IDs and logs on the board. Bring real decisions to the owner's inbox. Every existing approval rule still applies.
5. **Close finished work.** Recheck the latest message and queue, then use `t3_thread_organize` with `action: settle`. For a blocked conversation, first record the blocker, owner and next check on the board. Leave it open if it is the only way to resume.
6. **Confirm.** Read back each reply and list the threads again. Keep the settled IDs so any can be reopened with `unsettle`.

Tell the owner what closed, what moved forward and what needs their decision.
