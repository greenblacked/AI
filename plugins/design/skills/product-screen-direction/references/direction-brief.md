# Direction brief

Read at step 2 and step 3 of `SKILL.md`. It expands the four questions, the defaults to
name when they go unanswered, and the shape of the direction record.

## The four questions

Ask only the ones the brief and the project leave open, in one message.

| Question | What a useful answer contains | Default when unanswered |
| --- | --- | --- |
| The decision | One verb and one object: approve a refund, pick the next incident, compare two plans | The most frequent action the screen's data supports, named as an assumption |
| The person and situation | Role, device, frequency, time pressure, comparing many or working on one | A repeat user on a desktop, working through many records |
| The real data | Record names, the fields shown, typical and extreme values, the states that occur | The project's schema or fixtures; otherwise labelled placeholders |
| What it must not look like | A refused default, a reference screen, an anti-reference | The metric-card row and decorative chart, unless the decision is a comparison of totals |

A useful answer is concrete. "Operators" is weaker than "on-call engineers opening the
queue at the start of a shift on a laptop". "Sales data" is weaker than "one row per
deal, with stage, owner, value and days since last contact".

## Follow-ups worth one more question

Only when the answer would change the composition:

- Does the screen lead to an action, or is it read and left?
- Is there a state the user cares about most, such as the empty first day or a failed
  sync?
- Must the screen match a named existing screen exactly?

## Stakes

| Screen | Questions to settle |
| --- | --- |
| Customer-facing screen that ships | All four, plus the record shown for confirmation |
| Internal tool or admin mock | The decision and the real data |
| Throwaway sketch | None; name the defaults used |

## Direction record

Keep it short. One line per item is enough.

```markdown
# Screen direction: [screen]

- Inherited: [design system, tokens, adjacent screen reused]
- Decision: [who decides what, how often]
- Person and situation: [role, device, pressure, many or one]
- Real data: [records, fields, extremes, states]
- Refused default: [the composition this screen will not fall back to]
- Carrying element: [the one element that carries the decision, and where it sits]
- Open questions: [anything escalated, and who decides]
```

Return the record in the response with redacted or synthetic examples. When the user changes
an answer, revise the proposed record before recommending changes, so the next review judges
against the current direction.
