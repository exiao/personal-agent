# Decisions

The interactive director in the owner's chat asks for decisions and records the answers. Brief may list decisions in its report as plain text. Other scheduled jobs and workers never ask. They record what is needed in their run notes or report, and the shared urgent-relay rule still applies.

**Ask.** Show the evidence first. Then ask one self-contained question with two or three short options, recommended first. Name actual outcomes, such as “Students only” or “Anyone with the link”. With `ask_user` in T3, set `allowComment: false` and `allowFreeform: false` so the card shows one reply box.

**No answer.** An open question card holds the turn, and every message behind it waits. Use a card only if it closes on its own. The Pi preset closes `ask_user` cards after three minutes. Otherwise ask in normal text and end the turn. When a card closes unanswered:

1. Keep the decision open in the register as waiting for the owner.
2. Finish work that doesn't depend on it.
3. End the turn with the question as normal text: a short label, the options and your recommendation. Don't reopen the card.
4. End later updates with a one-line “Waiting on you” list until they answer.

**Ready pull requests.** Ask for the merge as soon as reviews and checks pass on the current head. When the owner says yes, recheck the approved head, checks, conflicts and holds, then merge right away in that chat if permitted, or hand it to Execute.

**The answer.** Silence, a timeout, a cancelled card or a deferral approves nothing. Match a late answer to the current item and revision, and recheck holds before acting. For a pull request, record its link and the exact head the owner approved. Report the result, then close the item only with proof.
