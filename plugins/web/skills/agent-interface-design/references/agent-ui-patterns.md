# Agent UI patterns

Read this when laying out a turn, a tool-call row, an approval or a cost display. The steps in `SKILL.md` say what to decide; this file gives the shapes.

## Turn states and live controls

| State | User sees | Live controls | On reload |
| --- | --- | --- | --- |
| Thinking | Named phase, elapsed time | Stop | Resume the view, not a new run |
| Streaming | Text arriving, caret at the end | Stop | Show text received so far, marked partial |
| Running a tool | Row in running state | Stop | Row keeps its state from the server |
| Awaiting approval | Prompt with action and scope | Approve, deny, stop | Prompt still pending |
| Failed | Failing step named | Retry, edit, dismiss | Same failure, same options |
| Cancelled | What stopped, what took effect | Resume or retry | Same |
| Done | Result, rows, totals | Feedback, copy, rerun | Same |

State lives on the server or in durable storage so a reload, a second tab and a mobile client agree. A state held only in the page is a state the user loses.

## Tool-call row anatomy

- Status icon plus a text status, so colour is never the only signal.
- Verb-first label: "Searched the repository", "Edited three files".
- Target in a stable monospace or chip form.
- Duration once finished; a live timer while running.
- Expander for arguments and result, with a copy control.
- A marker for side effects: read-only calls and writes look different.
- Failed rows stay in place and open to the error detail.

Group runs of the same call under a counted row ("Read 14 files") that expands to the individual rows. Do not hide a failed call inside a group; surface it on the group row.

## Approval prompt

Contents, in order: the action in plain words, the target, the scope it grants (this call, this session, this folder), whether it can be undone, then the controls. Deny is as prominent as approve. For destructive or external actions, do not preselect approve and do not bind Enter to it.

After the decision the prompt collapses to a row: "Approved by you at 14:02, scope this session" or "Denied". The row is part of the transcript and survives export. A remembered rule appears in a settings list with its scope and a revoke control.

When the user is away, say what the agent does while waiting: pauses, skips the step or fails the turn. Time out to the safe choice, never to approval.

## Failure and retry

Four causes, four next actions:

| Cause | Say | Offer |
| --- | --- | --- |
| Model error or overload | The model did not respond | Retry the turn |
| Tool error | The named tool failed, with its message | Retry the step, edit the input, skip |
| Permission denied | Which permission, who can grant it | Request it, continue without |
| Time limit reached | Which step, and how long it ran | Retry, allow longer, cancel |

State what had already happened before the failure. A retry that repeats a side-effecting step needs its own confirmation or an idempotency guarantee the interface can state.

## Disclosure and feedback

- Label generated content near where it appears: a badge, a byline or a caption. Keep the label when the content is copied, exported or sent, where the context calls for it.
- Put each source beside the claim it supports; a list at the bottom that cannot be matched to claims is decoration.
- Give a plain statement of what the feature can get wrong, once, where the user starts, and again at moments of high stakes.
- Feedback sits on the answer: a positive and a negative control, then an optional reason from a short list plus free text. Do not ask for a reason before the rating is stored.
- Provide a route to a person for decisions about money, health, safety or legal standing.

## Cost and usage

- Name the unit every time: tokens, credits, a currency or seconds.
- Same unit at every level: call, turn, session. Show a sum that visibly adds up.
- Separate input from output when they are priced differently, and separate cached from uncached only if the user can act on it.
- Before an expensive action show an estimate marked as an estimate with a range; after it, the actual.
- Quota display: used, remaining, reset time, and what happens at zero (blocked, slowed, or billed).
- Check current rates and limits against the provider's documentation; do not hard-code them in copy.

## Review checklist

- Every state in the table has a screen and a reload behaviour.
- Stop works in every running state and reports what took effect.
- Every approval leaves a row after the decision.
- Each failure cause has its own message and next action.
- Every number on screen carries a unit and a scope.
- No status relies on colour alone.
- Streaming text does not steal scroll and is announced politely to assistive technology, not word by word.
