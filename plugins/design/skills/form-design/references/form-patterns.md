# Form patterns

## Contents

- Cutting fields
- Labels, hints and grouping
- Validation timing
- Error messages
- One page or several steps
- Keyboard and completion

## Cutting fields

For each field, ask:

- What breaks if this is removed?
- Do we already have this, or can we derive it?
- Is this asked at the right moment, or could it be collected later?
- Is it required, or just nice to have?

A field that survives none of these is cut. A field that can be collected later is deferred. The shortest form that completes the task converts best and has the least to protect.

## Labels, hints and grouping

- **Label above the field**, always visible, associated programmatically. Placeholder text is a hint, never a label.
- **Hint below the label** for format that is not obvious: "DD/MM/YYYY", "at least 10 characters". Do not put the hint only in the placeholder.
- **Group** related fields under a short heading — "Contact", "Payment", "Delivery" — so a long form reads as a few short ones.
- **Field width** should hint at the expected length: a short field for a postcode, a wide one for an address line.
- **Autocomplete** attributes so the browser can fill known values; this alone removes a large share of typing on mobile.

## Validation timing

| Trigger | Use for | Never |
| --- | --- | --- |
| On submit | The whole form | — |
| On blur | One field, after the user leaves it | Flagging before they finish |
| On every keystroke | Nothing | A half-typed value reads as wrong |
| On paste | Nothing special; let blur handle it | — |

On a failed submit, move focus once: to the error summary when the form shows one, otherwise to the first field with an error, scrolled into view. Re-run the whole validation each submit.

## Error messages

- Next to the field, in text, associated with it — not colour alone, not only at the top.
- Name the fix: "Enter a date in DD/MM/YYYY", "This email is already registered — sign in instead".
- Keep what the user typed so they can correct it.
- For a whole-form failure, add a summary at the top with links to each field. Focus goes to the summary, and each link moves focus to its field.
- Do not shout: one message per field, and no exclamation marks.

## One page or several steps

- **One page** when the form is short or the fields are related, so the user sees the whole ask and can complete it in one pass.
- **Several steps** when the form is long, or the steps are genuinely distinct (identity, payment, confirmation), so each screen has one job.
- For multi-step, show progress ("Step 2 of 3"), allow going back without losing data, and do not make the user re-enter anything.
- Never split a form into steps only to hide its length.

## Keyboard and completion

- Tab order follows the reading order; no positive `tabindex` games.
- Visible focus on every field and button.
- Enter submits from a text field; a multiline field does not.
- Do not rely on a mouse for anything required — date pickers, selects and file inputs all need a keyboard path.
- Save progress for a long form, or warn before losing it.

## Input that is easy to lose or get wrong

- **Failed submit.** Re-render with every field still holding what the user entered, including the ones that were valid. The only value that may be cleared is a password or a one-time code, and then only when the server cannot tell the user which was wrong. File inputs cannot be refilled by script, so show the chosen file name and keep the upload.
- **Paste.** Never block paste or drop on any field. Do not cancel the paste event on a password, a confirmation or a code field. Trim stray spaces and line breaks from pasted values instead of rejecting them, but only in fields whose format cannot contain that whitespace (codes, card numbers, email addresses). Keep a password or passphrase exactly as pasted, because trimming would change it.
- **Errors persist until fixed.** An error clears when the field becomes valid, checked on input after the first error has been shown, not on a timer, on blur of another field or on the next click. A toast alone is not an error message; it can disappear before it is read.
- **Unsaved-changes guard.** Warn before navigation, close or reload only when the form is dirty, meaning at least one value differs from the saved one. Compare against the saved state, so typing a character and deleting it does not count. Drop the listener after a successful save and after cancel. The browser's own prompt cannot be customised, so the in-app route change needs its own dialog offering Save, Discard and Keep editing.
- **Code entry.** For a one-time code use a single input with a numeric keyboard hint, an autofill hint for one-time codes and a length equal to the code. If the design uses separate boxes, each box must accept a pasted whole code, move focus on entry, and step back on delete. Show the expected length in the label, and allow a resend after a stated wait.
- **Unit-bearing numbers.** Put the unit outside the field, as a fixed suffix or a select, never inside the value the user types. Accept the number alone and tell the user when a unit is converted. State the allowed range in the hint, and accept the user's decimal separator rather than rejecting a comma. Use a text input with a numeric keyboard hint rather than a spinner when the value is an identifier or can be long.
