import type { ExtensionAPI } from '@earendil-works/pi-coding-agent';

// pi-ask-user waits forever unless called with `timeout`, which it has no setting for and hides from the model.
// Close unanswered questions so they can't block a thread, and report that apart from a real cancel.
const TIMEOUT_MS = 3 * 60_000;

export default function (pi: ExtensionAPI) {
  const started = new Map<string, number>();

  pi.on('tool_call', (event) => {
    if (event.toolName !== 'ask_user') return;
    (event.input as { timeout?: number }).timeout = TIMEOUT_MS;
    started.set(event.toolCallId, Date.now());
  });

  pi.on('tool_result', (event) => {
    if (event.toolName !== 'ask_user') return;
    const start = started.get(event.toolCallId);
    started.delete(event.toolCallId);
    const cancelled = (event.details as { cancelled?: boolean } | undefined)?.cancelled;
    // Timers can fire a few ms early.
    if (!cancelled || start === undefined || Date.now() - start < TIMEOUT_MS - 100) return;
    return {
      content: [{
        type: 'text',
        text: 'No answer within 3 minutes, so the question closed. The user did not decline, and this approves nothing. '
          + 'Finish any work that does not depend on the answer. Then end your turn with the question, its options and your recommendation as normal text. '
          + 'Do not call ask_user again for it. The reply will arrive as a new message.',
      }],
    };
  });
}
