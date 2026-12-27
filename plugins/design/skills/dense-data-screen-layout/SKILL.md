---
name: dense-data-screen-layout
description: "Lay out a data-heavy application screen people work in all day: start from the recurring task and the one decision the screen supports, choose columns by what is compared or acted on, align numbers and text properly, set sort, filter and search defaults, keep filters visible and in the URL, design bulk and row actions, density, sticky headers, paging and the loading, empty and error states. Use when designing or fixing an admin table, list, inbox or dashboard-as-app. Casual asks include \"design the orders table\", \"filters keep resetting\", \"how do bulk actions work\" or \"table or cards for these records\". Not for charts (data-visualisation), reflow on small screens (responsive-design), building the page (website-builder), or the app's navigation (information-architecture)."
allowed-tools: Read, Grep, Glob
---

# Dense data screen layout

A data screen is finished when it supports one recurring task, every column earns its place by being compared or acted on, filters are visible and survive a reload, and the table has a designed state for loading, empty, zero results and error.

Dense screens fail in quiet ways. Cards for records people need to compare force the eye to hop between boxes instead of scanning a column. A filter hidden in a drawer leaves the user wondering why rows are missing. Filters that reset on back send someone who opened a row to the start of their work. A table that scrolls sideways with no fixed key column loses the row identity the moment it moves. Each is a small layout decision; this skill makes them together, starting from what the person is trying to get done.

## Scope

Use for: designing or redesigning an admin table, list, inbox or dashboard that is used as an application; choosing columns and their order; setting sort, filter and search defaults; designing bulk and row actions; choosing paging, infinite scroll or virtualisation; designing the empty, zero-result, loading and error states of the table itself; checking the grid by keyboard.

Do not use for: charts and graphs, which is `data-visualisation`; reflowing the screen on a phone, which is `responsive-design`; building the page or tiling a dashboard, which is `website-builder`; the app's navigation and where screens live, which is `information-architecture`; hierarchy, type and colour, which is `visual-design`; a usability review of the whole flow, which is `ui-ux-review`; a form on the screen, which is `form-design`; an on-call or service dashboard, which is `service-dashboard-rebuild`.

## Workflow

### 1. Name the task and the decision

Write one sentence: who uses this screen, how often, and what single decision it supports ("which failed payments to retry first"). Everything on the screen either serves that decision or goes. A screen with no named decision becomes a dump of every field.

### 2. Choose columns by comparison and action

Keep a column only if the user compares values across rows or acts on it. Put the identifying column first, then the ones that drive the decision, then the rest. Cut columns nobody sorts by or reads; offer them in a column picker instead.

### 3. Show a KPI card only with a target or comparison

A headline number with no target, prior period or benchmark gives the user nothing to act on. Add one of those or leave the card out. Totals above a table must reconcile with the rows after filtering: see `references/table-and-filter-patterns.md`, section "KPI cards and totals".

### 4. Align and format for scanning

Right-align numbers and use tabular figures so digits line up; left-align text. Put units in the header, not in every cell. Keep one date and one currency format across the screen. See `references/table-and-filter-patterns.md` for the full rules.

### 5. Set sort, filter and search defaults

Default sort answers the decision (newest first, highest risk first), not the database order. Show the active filters as removable chips above the table, keep sort and filters in the URL so back, reload and sharing all work, and show the result count.

### 6. Design selection and actions

One primary action for the screen, a small set of row actions, the rest in a menu. Selecting rows raises a persistent bar with the selection count and the bulk actions; say what "select all" covers when results span pages.

### 7. Pick the density and the scroll model

Offer compact and comfortable as a user setting, not a redesign. Keep the header and the key column sticky. Choose paging, infinite scroll or virtualisation by whether people return to a place in the list; a dense list needs a stable scroll position.

### 8. Design the table's own states

Loading keeps the layout with placeholder rows. Empty explains what will appear and offers the first action. Zero results names the filters causing it and clears them in one step. Error keeps the last good data where it can and offers a retry.

### 9. Check the grid by keyboard

Arrow keys move between cells or rows, space selects, enter opens, and focus is always visible. Truncate with an ellipsis only where the full value is reachable by tooltip, expand or detail view.

## Anti-patterns

**Card grid for comparable records.** The user cannot scan one attribute down a column.

**Hidden filters.** Rows are missing and nothing says why.

**Filters that reset on back.** Opening a row costs the user their place and their query.

**Columns nobody sorts by.** Width spent on fields that drive no decision.

**Horizontal scroll without a sticky key column.** Values drift away from the row they belong to.

**Bulk actions with no count.** The user cannot tell how many rows an action will touch.

**KPI card with no target.** A big number the user cannot judge as good or bad.

**Totals that ignore the filter.** The header says 1,240 while the rows add up to 310.

**Truncation with no way to read the rest.** The value is cut and unrecoverable.

## References

- `references/table-and-filter-patterns.md`: read for the column and alignment rules, KPI cards and reconciling totals, the filter and URL-state pattern, selection and bulk-action behaviour, the density and sticky rules, the paging decision, the four table states and the keyboard model.
