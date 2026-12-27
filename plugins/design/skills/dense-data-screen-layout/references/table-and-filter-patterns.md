# Table and filter patterns

## Contents

- Columns and alignment
- Sort, filter and search
- Selection and actions
- Density and sticky regions
- Paging, infinite scroll and virtualisation
- Table states
- Keyboard and truncation

## Columns and alignment

For each candidate column, ask:

- Does the user compare this value across rows?
- Does the user act on it, or decide from it?
- Would anyone notice if it were removed?

A column that fails all three moves to a column picker or the detail view.

- **Order**: identifier first, then decision-driving columns, then reference data, then actions last.
- **Numbers** right-aligned, with tabular figures and a consistent number of decimals, so digits stack and magnitude reads at a glance.
- **Text** left-aligned. **Dates** in one format, sortable, with the timezone stated once.
- **Units** in the header ("Amount (EUR)", "Latency (ms)"), not repeated in each cell.
- **Status** as a short word with a restrained marker, never colour alone.
- Header text aligns with its column; a sortable header shows the current direction.

## Sort, filter and search

- **Default sort** answers the screen's decision: most recent, most overdue, highest risk. State it in the header.
- **Search** for a known item by name or id; **filters** for narrowing a set by attribute. Do not make search do the work of filters.
- **Show filters**, do not hide them behind a closed drawer. Applied filters appear as removable chips above the table, with a "Clear all" and the result count.
- **Keep state in the URL**: sort, filters, search term, page and page size. Back, reload, a bookmark and a pasted link then all restore the same view.
- **Remember the last view** per user for the screens they return to daily, and offer named saved views for the recurring ones.
- Apply a filter immediately when results are fast; use an explicit apply button when each change is slow or several fields combine.

## Selection and actions

- A checkbox column at the left; a header checkbox that selects the visible page.
- When rows are selected, a **persistent bar** shows "12 selected" and the bulk actions, and stays in view while scrolling.
- When results span pages, say exactly what "select all" covers: "All 25 on this page are selected. Select all 1,340 matching the filters."
- **One primary action** for the screen, placed at the top. **Row actions**: at most two visible, the rest in an overflow menu. A destructive action asks for confirmation that states the count.
- Clicking the row opens its detail; the action cells do not hijack that click.

## Density and sticky regions

- **Compact** and **comfortable** are a user setting that changes row height and padding only, never the columns or the information.
- Keep a minimum target size in compact mode so rows stay clickable.
- **Sticky header** always. **Sticky first column** (the identifier) whenever the table can scroll sideways, so every value stays tied to its row. Sticky selection and action columns on the edges where they are used.
- Let the user resize and hide columns; remember the choice.

## Paging, infinite scroll and virtualisation

| Model | Use when | Cost |
| --- | --- | --- |
| Pagination | People return to a position, compare pages, or need a total | An extra click per page |
| Infinite scroll | Browsing a feed with no target row | Position and footer are lost; hard to share |
| Virtualised list | Thousands of rows that must scroll as one | Needs fixed or measured row heights; find-in-page misses unrendered rows |

A dense list needs a stable scroll position: restore it when the user returns from a detail view, do not shift rows while data refreshes, and insert new rows behind a "3 new items" prompt rather than above the one being read.

## Table states

- **Loading**: keep the header and layout; show placeholder rows of the real height so nothing jumps when data arrives.
- **Empty** (nothing exists yet): say what will appear here and offer the first action.
- **Zero results** (filters match nothing): name the active filters and offer one step to clear them.
- **Error**: say what failed in plain words, keep the last good data visible if there is any, and offer a retry. A partial failure marks the affected rows or columns rather than blanking the table.

## Keyboard and truncation

- Tab enters the grid once; arrow keys move between rows or cells; space toggles selection; enter opens the row; escape closes a menu or clears the selection.
- Focus is visible on the active row or cell and never lost when data refreshes.
- Sortable headers are buttons reachable by keyboard and announce the direction.
- **Truncate** long text with an ellipsis at the end, only in columns where the start identifies the value. Make the full value reachable by tooltip on hover and focus, or by expanding the row. Never truncate numbers or identifiers.
- For conformance to WCAG, hand the grid to `accessibility-audit`.

## KPI cards and totals

- A KPI card earns its place with a target, the previous period, a budget or a benchmark shown beside the value, and with a direction that says whether the change is good. Without one of those, drop the card or move the figure into the table's footer.
- Say what the comparison is: "vs last week", "target 95%". An unlabelled arrow is a guess.
- Every total, count and sum shown with the table follows the same filters as the rows. After a filter change, the result count, the footer sums and any card on the screen recompute from the same filtered set.
- Where a figure deliberately ignores the filter, such as an all-time total, label it so ("all accounts") and place it apart from the filtered figures.
- Reconcile by test: filter to a single row and confirm each total equals that row; filter to nothing and confirm the totals show zero or a dash, not the unfiltered value.
- With paging, state whether a sum covers the page or the whole result. Prefer the whole result, computed on the server.
- Rounded parts that do not add to a rounded whole need a note, or show more precision in the table than in the card.
