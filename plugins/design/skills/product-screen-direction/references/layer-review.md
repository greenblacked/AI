# Layer review

Read at step 5 of `SKILL.md`. Patterns are grouped by layer, deepest first. Each entry
says what to look for, what to do instead, and when the pattern is not a problem. A match
is a prompt to look, not a finding on its own.

## Layer 1: content and product truth

These have no tasteful variant. If one is confirmed, it is a finding.

| Pattern | Look for | Instead |
| --- | --- | --- |
| Hollow heading | A title or subtitle that promises a feeling rather than naming the task or the result, such as a phrase about clarity or productivity | Name the task, the queue or the result the screen shows |
| Invented figures | Round totals, growth percentages or counts with no source, used to fill a card | Use real values from the data, or leave the slot out |
| Placeholder content | "Item 1", lorem text, sample names that no real record would have | Synthetic examples matching the schema, or placeholders labelled as such |
| Stand-in visual | An abstract illustration or decorative graphic where the product's own data or screen should be | Show the real data, or nothing |
| Missing states | Only the happy path exists: no empty, loading, error, partial, zero or overflow state | Design each state the data can reach, with the next action in it |
| No point of view | Every section gives equal weight, so nothing says what matters on this screen | Give the carrying element from the direction record the most room |

## Layer 2: composition

Each of these has a sound variant when real content and the decision justify it.

| Pattern | Look for | Instead | Not a problem when |
| --- | --- | --- | --- |
| Metric-card row by default | Four equal summary cards across the top, whatever the task | Lead with the list, queue or detail the decision needs; show a total only if it changes an action | The decision really is comparing a few totals |
| Decorative chart | A chart that answers no question the user has on this screen | Remove it, or replace it with the comparison the decision needs | The chart answers a named question and is readable |
| Generic sidebar | Navigation items that mirror a template rather than this product's sections | Use the product's own sections and name them in its users' words | The navigation is the product's established one |
| Equal panels | Every block the same size, so the carrying element is lost | Size blocks by importance to the decision | The blocks really are peers, such as records in a list |
| Sections by habit | Blocks that exist because screens of this kind usually have them, such as a hero band or a welcome banner inside a tool | Keep only what serves the decision | The block carries a real task, such as a required notice |
| Hero inside a tool | Large marketing type and imagery at the top of an operational screen | Start with the task | The screen is a first-run state that must explain the product |
| Uniform rhythm | Every section spaced and framed identically, so grouping is invisible | Group related values with spacing and alignment | The content is genuinely uniform, such as a log |

## Layer 3: surface

Judge these last, and only when the deeper layers hold.

| Pattern | Look for | Instead | Not a problem when |
| --- | --- | --- | --- |
| One radius everywhere | The same large corner radius on controls, cards and panels | Follow the system's radii, smaller for controls | The design system sets it |
| Default shadow on everything | The same soft shadow on every surface, used instead of borders or spacing | Use borders, spacing or background tone to separate | Elevation marks a real layer, such as a menu |
| Decorative gradient or glow | Gradients, glows or blurred shapes behind content | A plain surface from the palette | The brand uses it deliberately |
| Glass panels | Translucent blurred panels as decoration | Solid surfaces | The system defines glass for a specific overlay |
| Unstyled icon set | Icons used as decoration beside every label | Use icons only where they speed recognition, in one style | Icons are functional and consistent |
| Pill controls everywhere | Fully rounded buttons and badges on every control | Follow the system's control shape | The system sets pill controls |
| Badges without data | Counts or labels on navigation that carry no real value | Show a badge only for a real count or an exceptional state | The badge shows a live value the user acts on |

## Order of fixes

1. Fix confirmed layer 1 findings first.
2. Then layer 2 findings that hide or weaken the decision.
3. Then layer 3, unless the user asked only for a surface change.

Report which layer each finding belongs to and why the fix starts there.
