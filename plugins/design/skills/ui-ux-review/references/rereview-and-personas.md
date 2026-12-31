# Persona and load check, and re-review

## Contents

- Persona and cognitive-load check
- Re-review mode

## Persona and cognitive-load check

Keep this to a few lines per screen. It exists to catch a design that was judged only from the author's own point of view.

Pick two personas from the user in step 1. The novice has never used the product and is in a hurry. The expert uses it daily and wants fewer steps. Add a third only when the task involves one, such as a user on a small phone, a slow connection or an assistive technology.

For each screen on the primary path, answer these in one line each:

| Question | A finding when |
| --- | --- |
| How many separate things ask for attention at first sight? | The primary action is not clearly one of the first few. |
| How many choices must be weighed before the next step? | More than a handful of equal-weight options, with no default or grouping. |
| What must the user remember from an earlier screen? | A value, rule or code that is not repeated where it is needed. |
| What does the novice need to know that the screen never says? | A term, icon or step assumes prior knowledge. |
| What does the expert have to repeat that could be remembered or skipped? | A shortcut, saved value or bulk path is missing on a frequent task. |

Write each result as an ordinary finding with the persona named in the problem line, the evidence and a consequence. A persona note with no consequence is an observation, and goes under "observations, not findings".

## Re-review mode

Use it when a previous review exists and the design has changed since.

1. Collect the earlier findings with their ids, severities and locators. If the locators no longer exist, say so and match by the task step instead.
2. Capture again under the same conditions as before (same viewports, same states), and check the captures as in step 2 of the workflow.
3. Give each earlier finding exactly one status, with a pointer to the new evidence:

   | Status | Meaning |
   | --- | --- |
   | fixed | The consequence can no longer occur. |
   | partly fixed | The cause is reduced but the consequence still occurs in some state or viewport. |
   | not fixed | Same behaviour as before. |
   | regressed | It was fixed once and is back, or the fix made it worse. |
   | no longer applicable | The element or flow is gone. State what replaced it. |

4. Only then walk the primary path again for new findings. Mark each new finding as pre-existing but missed, or introduced by a fix.
5. Report the open findings by severity, before and after, and the verdict on the highest remaining one. Do not rescore a finding to make progress look better; change a severity only with a stated reason.
