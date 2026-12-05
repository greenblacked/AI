# First-run patterns

## Contents

- The aha statement
- Blocking versus deferred setup
- Setup checklist
- Guided tour
- Sample data
- First-use empty states
- Permissions and questions in context
- Resume, skip and return
- The invited teammate
- Events for the funnel

## The aha statement

Write it as "a new user has succeeded when they have done X within Y minutes". Three tests:

- X is one action, not a list. "Created a project and invited the team" is two.
- X shows the value to the user, not to the business. "Completed their profile" is not value.
- Y is measurable from first sign-in, and is short enough that the user does it in the first session.

If two candidate actions compete, pick the one nearest the start of the product's job and treat the other as a later milestone.

## Blocking versus deferred setup

| Question | If yes | If no |
| --- | --- | --- |
| Is X impossible without this? | Keep it before X | Defer it |
| Can the product infer or default it? | Default it and offer a change later | Ask at the point of use |
| Is it for our reporting, not their benefit? | Defer, or drop it | Keep if it blocks X |

Keep the blocking steps in the order the user would do them, and show how many remain. Defer the rest to a moment after X, such as a prompt when the user returns, not a gate on first sign-in.

## Setup checklist

- Three to five items, each a verb the user does and each leading to X or to what X depends on.
- The first item is the aha action, or the one step before it.
- Items complete themselves when the user does the thing by any route, not only through the checklist.
- Show progress as completed over total. Do not reward trivial items with a full bar.
- Allow dismissal at any time, and keep a way back from a stable place such as the help menu.
- Retire it when X is reached or after the user dismisses it.

## Guided tour

Use a tour only for a dense interface with a fixed path.

- Trigger it from a user action, such as opening the screen for the first time with an offer, not on page load.
- Keep it to one screen's worth of steps, each pointing at a live control the user can use.
- Let the user act in the highlighted control rather than click Next.
- Provide a close control on every step and remember that it was closed.
- Prefer a single contextual hint at the moment of need over a sequence.

## Sample data

- Label it plainly as sample, visibly, wherever it appears.
- Make it realistic enough that the screens read as they will with real data.
- Provide one action to remove all of it, and remove it automatically when real data arrives where mixing would mislead.
- Keep it out of totals, billing, exports and anything shared with others.
- Offer it next to the real way in, not instead of it.

## First-use empty states

An empty state has four parts:

1. What this area will hold, in one line.
2. The single primary action that fills it.
3. Where relevant, a secondary route: import, connect or use a sample.
4. A preview or illustration of the populated state when the area is visual.

Differentiate three cases: never used, used and now empty after a filter, and empty because of an error. Only the first is a first-run state. Write the wording with `content-design`.

## Permissions and questions in context

- Ask at the moment the user starts the feature that needs the permission, after they have chosen to start it.
- Pair the request with one line stating what they get. Use the product's own pre-prompt before the system prompt where the system one can be refused once and not asked again. On iOS, Apple's Human Interface Guidelines (Privacy, pre-alert screens) say the pre-prompt carries a single button labelled "Continue" or "Next", never "Allow", that always opens the system alert, with no cancel or close.
- If the user declines the system alert, the feature degrades and says how to turn it on later; it does not block.
- Profile and preference questions follow the same rule: ask when the answer changes what the user sees, and say so.

## Resume, skip and return

- Persist state on the server, keyed to the user, so it survives a new device.
- Every non-blocking step has a skip that is as easy to find as the primary action and does not ask the user to confirm the skip.
- A user who returns mid-flow lands on the next incomplete step, not the first, with no replay of earlier screens.
- A user who returns after skipping everything sees the product with one quiet prompt towards X, shown once per session at most.
- When a blocking step is unfinished, say what is missing and take them straight to it.

## The invited teammate

The creator sets the account up; an invited teammate joins it. Differences to design for:

- Skip workspace creation, billing and any setup already done.
- Open on what exists and what is theirs: the project, the items assigned to them, the person who invited them.
- Define their own aha action, often "did a first piece of work in the shared space", with its own time budget.
- Carry the invitation context through signup so they never land on a generic welcome.
- Show a sample or a read-only view when the account is still empty, and tell them who can fill it.

## Events for the funnel

Emit, with a user identifier, account identifier, role (creator or invited) and timestamp:

- `signup_completed`
- one `first_run_step_viewed` and one `first_run_step_completed` per step, with the step name
- `first_run_step_skipped` per skipped step
- `activation_reached`, the aha action from the statement
- `first_run_dismissed` for a checklist or tour closed early

Keep the names stable across redesigns so the funnel can be compared. Reading the funnel, checking events for tracking artefacts and testing a change belongs to `activation-analysis`.
