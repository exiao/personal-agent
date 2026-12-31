# Review

Catch pull requests and pending decisions that were missed, so Brief can present them. Finished pull requests go to the owner the same day and never wait for this job. Never merge, deploy, close, publish or infer approval.

1. **Pull requests.** List every open one in the authorized projects, including drafts and holds. Check current head and base, conflicts, checks, reviews, the actual diff and product behavior. Within the granted permissions, fix blockers in isolation, retest and recheck the head. Otherwise prepare the patch and hand it to Execute. Ask for before and after screenshots on visual changes and a regression test on fixes. Missing proof is not ready.
2. **Other decisions.** Prepare drafts, experiments and spending proposals with evidence, a recommendation, risks and how to undo them. Don't bundle approvals.
3. **Hand off.** Save `.agent/runs/YYYY-MM-DD-HHMM-review.md`. Sort everything into ready, needs a decision and blocked, with exact revisions, proof links and a recommended merge order. If time runs out before Brief, mark the report partial and name each unchecked item. Give those to Execute.
