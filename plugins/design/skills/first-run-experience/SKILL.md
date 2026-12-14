---
name: first-run-experience
description: "Design the in-product first-run flow for a new user: name the one aha action and the time to reach it before drawing any screen, cut setup to what blocks that action and defer the rest, make the first screen a task rather than a tour, and choose between a checklist, a guided tour and sample data. Covers first-use empty states, permissions asked in context, resumable and skippable steps, users who stopped halfway, and a separate path for an invited teammate. Use for \"design onboarding for new users of the app\", \"what should a new user see first\", \"the dashboard is empty after signup\" or \"should we add a product tour\". Not for onboarding emails (lifecycle-sequence-design), new-hire onboarding (onboarding-plan), diagnosing activation metrics (activation-analysis), wording (content-design), single forms (form-design), navigation (information-architecture) or a screen review (ui-ux-review)."
allowed-tools: Read, Grep, Glob
---

# First-run experience

A first-run flow is finished when a new user reaches the one action that shows them the product's value within a stated time, having been asked only for what that action needs.

First-run flows fail because they are designed as a welcome rather than as a route. A tour explains six features the user has no reason to care about yet. A profile form asks for a job title before the product has earned it. A dashboard that is empty on arrival gives the user nothing to do and no sign of what it would look like with data. Each screen was added for a reasonable internal reason; none of them gets the user to the point where the product proves itself. This skill starts from that point and works backwards.

## Scope

Use for: designing or redesigning what a new user sees from first sign-in to first value; choosing between a checklist, a tour and sample data; designing first-use empty states; deciding when to ask for permissions; planning the path for a returning user who did not finish, and for a teammate who was invited rather than the creator of the account.

Do not use for: onboarding and lifecycle emails, which is `lifecycle-sequence-design`; onboarding a new hire, which is `onboarding-plan`; defining activation from data and finding where users stall, which is `activation-analysis`; the wording of buttons, empty states and prompts, which is `content-design`; the fields of a single form such as signup, which is `form-design`; the sitemap and navigation, which is `information-architecture`; a usability review of an existing screen, which is `ui-ux-review`.

## Workflow

### 1. Name the aha action and its time budget

Write one sentence: "A new user has succeeded when they have done X within Y minutes of first sign-in." X is a single action that makes the value visible, such as sending the first message, seeing their own data on a chart or creating the first project or saving the first file. Y is a number the team can measure. If X cannot be named, stop; no screen design fixes that, and `activation-analysis` is the way to find it from data. Every later step is judged by whether it moves the user towards X or delays it.

### 2. Cut setup to what blocks the action

List every step the current or proposed flow asks of the user. For each, ask whether X is impossible without it. Keep the steps that are blockers: a workspace name the product cannot work without, a connection the data comes from. Defer the rest to after X: profile questions, team size, preferences, billing, notifications. Collect what the product can infer, and ask for the remainder once the user has a reason to answer.

### 3. Make the first screen a task

The first screen after signup puts the user inside X, not in front of an introduction to it. Pre-fill what is known, focus the first input and show the primary action as the single dominant control. A welcome screen is acceptable only if it carries that action itself.

### 4. Choose the guidance pattern

| Pattern | Fits when | Fails when |
| --- | --- | --- |
| Setup checklist | Several blocking steps exist and order matters little | The list is long or restates optional features |
| Guided tour | The interface is dense and the task has one fixed path | It plays before the user has a goal, or covers screens they will not visit |
| Sample data | Value only shows with data and getting real data is slow | The sample cannot be told from real data or cannot be cleared |

Use one pattern as the spine and the others only where it cannot reach. Read `references/first-run-patterns.md` for the detail of each.

### 5. Design first-use empty states

An empty screen is the user's first view of most of the product. Show what the screen will hold, one primary action that fills it and, where it helps, a sample. Never leave a bare table or an empty chart with no direction.

### 6. Ask for permissions and information in context

Ask for notifications, location, contacts or an integration at the moment the user triggers the feature that needs it, with one line on what they get. A permission request before the user has seen any value tends to be refused more often than the same request in context, and a refusal at the operating-system level is hard to reverse.

### 7. Make every step skippable and resumable

Each non-blocking step has a visible skip that does not punish the user, and every step records its state so the user can leave and return to the same place. Progress persists across sessions and devices. A checklist can be dismissed and recovered from a stable place such as a help menu.

### 8. Plan the returning and invited paths

A user who stopped halfway returns to where they left off, with the next step offered once and no replay of the introduction. An invited teammate joins an account that already has a workspace, data and settings, so their aha action differs from the creator's: show them what exists, what is theirs to do first and who invited them, and skip the setup the creator finished.

### 9. Instrument it and hand off the analysis

Emit an event for the activation milestone from step 1 and one event per step, with a stable user identifier and a timestamp, so a step funnel can be built. Designing the events belongs here; reading the funnel, finding the biggest drop and testing a fix is `activation-analysis`.

## Anti-patterns

**Modal tour on first load.** It covers the product the user came to see, explains features before they have a goal, and is dismissed unread.

**Forced profile questions.** Role, company size and referral source asked before any value, so the user pays first and gets the product second.

**Empty dashboard.** The user lands on blank panels with nothing to do and no sign of what the screen would show.

**Permission wall.** Notification, location and contacts requests stacked before the first screen, with no stated benefit.

**Checklist that cannot be dismissed.** A permanent panel of optional items that stays after the user has what they came for.

**Same flow for everyone.** An invited teammate walked through workspace creation that already happened.

## References

- `references/first-run-patterns.md`: read for how to choose and build a checklist, tour or sample data, the first-use empty-state anatomy, the permission-in-context rules, resume and skip behaviour, the invited-user path and the event list for the funnel.
