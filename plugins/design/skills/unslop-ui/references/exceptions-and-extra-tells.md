# Exceptions and extra tells

Read this before flagging a tell, and again when a screen shows gradient text, a band of large numbers or a count.

## The exception test

A pattern is a tell only when it carries no meaning on this screen. Before flagging, answer four questions from the screen, the code or the user's description.

1. Does the pattern let the user do or know something that nothing else on the screen does?
2. Does the product use it the same way everywhere, so it works as a convention rather than a one-off?
3. Would removing it make a decision slower or a state harder to tell apart?
4. Did the user or the repository supply it as a requirement, a brand rule or an existing component?

Consistency alone is not an exception: question 2 counts only when question 1 or 3 is also yes, so a decorative colored left border (tell 1) applied to every card is still flagged.

If question 1, 3 or 4 is yes, record the item as "excepted" with the reason, leave it alone and list it in the table so the reader sees it was considered. Otherwise flag it. When the evidence is missing, say so and ask for it rather than guessing in either direction.

Examples of an exception: a left edge that matches a status legend shown elsewhere on the screen; a badge on the single state that needs attention; a count that is also the active filter; a brand gradient the design system names.

## Gradient text

Solid text color carries hierarchy through size and weight. Gradient fill changes contrast along the word, so part of it can fall below a readable ratio, and it may lose its fill in forced-color modes. Replace it with one palette color. Hand a contrast check to accessibility-audit.

## Decorative stat hero

A row of oversized numbers with small captions at the top of a screen looks like a dashboard but often decides nothing. Test each figure: what would the user do differently if it changed? Keep it when it has an owner, a target or a comparison. Drop it otherwise, or fold the one useful figure into the page heading. Layout of figures that are kept belongs to dense-data-screen-layout.

## Redundant counts

Delete a count when the same information is visible: the number of rows beside a short list, a tab count equal to the one list under the tab, a badge on a menu entry that the page itself opens. Keep a count that is the total behind a filter, a number of unread or failed items the user must clear, or a limit the user is approaching.
