---
name: unslop-ui
description: "Review or generate an interface so it does not look AI-generated. Walks a screen or component against ten concrete tells (colored left borders, extra explanatory text, nested modals, fragmented copy, over-use of badges, layout shift, non-clickable rows, inconsistent skeletons) and returns the smallest fixes. Use whenever someone says the UI looks AI-made, sloppy, generic, or generated, or asks to unslop a screen, fix AI UI tells, remove the colored left border, make the full row clickable, use one skeleton, or write plain copy. Not for a full usability heuristic review (ui-ux-review), WCAG audit (accessibility-audit), marketing page distinctiveness (distinctive-page-design), or writing microcopy from scratch (content-design)."
allowed-tools: Read, Grep, Glob
---

# Unslop UI

An interface is unslopped when none of the ten AI-generated tells remain and the remaining design decisions come from real product constraints or studied production apps rather than from the average model output.

AI-generated UIs converge on the same cheap patterns because they are statistically common in training data: a colored left border on every card, a paragraph of help text that restates the label, stacked modals, fragmented short sentences, badges on every row, layout that jumps when data arrives, a tiny "View" link instead of a clickable row, and a different skeleton for every list. Each one is harmless alone and obvious together. This skill exists to name them, force a critique-and-delete pass, and replace them with the pattern a real app already uses.

## Scope

Use for: reviewing a screen, component, mock or code for AI-generated tells; generating a new interface and wanting it to avoid the default AI look; applying the ten rules from the unslop video to an existing design; checking skeletons, hit targets, copy density and modal nesting.

Do not use for: a full usability heuristic review with severity and task-path walk (ui-ux-review); a WCAG conformance audit (accessibility-audit); making a marketing or landing page distinctive from the generic AI page (distinctive-page-design); writing or rewriting interface copy from first principles (content-design); defining tokens or component states (design-system); or building and deploying a site (website-builder).

## Workflow

### 1. Name the screen and the tells present

Look at the interface (screenshot, code, or description). List which of the ten tells are visible. Do not invent tells that are not there.

### 2. Apply the ten rules

For each tell that is present, apply the corresponding fix. The rules are:

1. **No colored left borders.** Remove decorative colored left edges on cards, lists or rows. If status must be shown, use a small icon, text label or a badge only when the status is exceptional.
2. **Delete extra text.** Cut any paragraph that restates what the UI already shows (the field label, the button, the heading). Keep only text that adds a fact the user cannot get from the control itself.
3. **Never nest modals.** One dialog at a time. If a second confirmation is needed, replace the first dialog or use an inline confirmation.
4. **Write plain copy.** Prefer short declarative sentences. Avoid the fragmented, list-like style common in AI output. Hand the actual rewriting to content-design when the volume is more than a few strings.
5. **Critique it, then delete more.** After the first pass, read the screen again and cut another 20 percent of the remaining explanatory text.
6. **Badges are for exceptions.** A badge appears only for a state that is rare or requires attention (error, pending review, new). Do not badge every row.
7. **No layout shift.** Reserve space for images, avatars and dynamic content. Skeletons and real content must occupy the same slots.
8. **Make the full row clickable.** The entire row or card is the hit target. A separate "View" or "Details" link is unnecessary when the row itself navigates.
9. **Study real apps.** Before inventing a layout, name two production apps that solve the same job and note one pattern each uses. Prefer that pattern over a novel arrangement.
10. **Use one skeleton.** All loading states in the same list or screen use the same skeleton shape. Do not mix different skeleton designs.

### 3. Propose the smallest fix for each tell

For each tell, state the current evidence and the smallest change that removes it. Prefer deletion over addition.

### 4. Hand off what this skill does not own

- Copy longer than a few strings goes to content-design.
- A full task-path usability review goes to ui-ux-review.
- Accessibility checks go to accessibility-audit.
- Landing-page visual distinctiveness goes to distinctive-page-design.

## Output format

```markdown
## Unslop review — [screen]

| Tell | Present? | Evidence | Fix |
| --- | --- | --- | --- |
| Colored left border | yes | card border-left: 4px solid blue | remove the border |
| Extra text | yes | paragraph under the export button | delete the paragraph |

## Studied patterns
[Two real apps and one pattern each.]

## Hand-offs
[What was sent to another skill and why.]
```

## Anti-patterns

**Adding more decoration to "make it less AI".** A colored border replaced by a gradient or an icon is still decoration. Delete first.

**Nesting a confirmation inside a modal.** The second dialog is the tell. Replace the first dialog or confirm inline.

**A different skeleton for every list.** Inconsistent skeletons are a stronger AI tell than no skeleton. Use one shape.

**Leaving the tiny View link.** The row is the control. Making only the text clickable forces a precise aim for no benefit.

**Inventing a layout instead of studying one.** The average model layout is the problem. Name a real app and copy its pattern.
