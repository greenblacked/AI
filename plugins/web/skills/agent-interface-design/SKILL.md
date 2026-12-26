---
name: agent-interface-design
description: "Design the interface for an AI or agent feature: how tool calls appear as rows, how progress and streaming output show with a stop control that always works, how approvals stay visible after they are decided, how failures and retries read, how AI-generated content is disclosed and rated, and how cost or token totals roll up with units. Use for \"design the UI for our agent\", \"how should tool calls look in the chat\", \"where does the approve button go\", \"what happens in the UI when the model fails midway\" or \"show token usage to users\". Not for the agent's loop or tool design (agent-architecture-choice, mcp-server-design), model latency budgets (llm-latency-budget), motion (motion-showcase), product copy (content-design), accessibility conformance (accessibility-audit) or a review of a built screen (ui-ux-review)."
allowed-tools: Read, Grep, Glob
---

# Agent interface design

An agent interface is finished when a user can answer four questions at any moment without asking the agent: what is it doing, what has it already done on my behalf, what can I stop or undo, and what did that cost.

Agent features fail in the interface, not the model. Work happens out of sight, so a long pause reads as a hang. An approval prompt vanishes after a click and nobody can later say what was allowed. A failure collapses into a generic apology that hides which step broke. Treat each of these as a state the screen must represent, not as chat text.

## Scope

Use for: the visual and interaction design of agent turns, tool-call rows, streaming, stop and resume, approval prompts, errors and retries, AI disclosure, feedback controls and cost display.

Do not use for: choosing the agent's loop, tools or memory, which is `agent-architecture-choice`, `agent-memory-design` and `mcp-server-design`; shaping what a tool returns to the model, which is `tool-result-shaping`; latency targets, which is `llm-latency-budget`; wording of messages, which is `content-design`; motion, which is `motion-showcase`; a WCAG audit, which is `accessibility-audit`; critique of a finished screen, which is `ui-ux-review`.

## Workflow

### 1. List the states before drawing any

Write the turn as a state machine: idle, thinking, streaming, running a tool, waiting for approval, paused, failed, cancelled, done. For each state record what the user sees, which controls are live and what happens if they reload. A state with no answer is the first defect.

### 2. Render each tool call as a row, not prose

One row per call, in the order it ran: a verb-first label of the action, the target, a status (queued, running, done, failed, skipped) and a duration once finished. Collapse the arguments and result behind an expander; show them in full on demand and never truncate silently. Group repeated calls of one kind under a single counted row. Keep rows after the turn ends so the user can audit what happened.

### 3. Show progress that matches what is known

Use a determinate indicator only when the total is known. Otherwise show the current step by name and elapsed time, not an endless spinner. Stream text so the first token appears quickly, keep the scroll position the user chose, and mark where output is still arriving.

### 4. Make stop always available and honest

Place one stop control where the user is looking, live in every running state. On press, acknowledge at once, then state what actually stopped and what already took effect: a cancelled run may have written files or sent messages. Offer undo only for actions that can really be reversed. Keep partial output, labelled as partial.

### 5. Keep approvals visible after they are decided

A pending approval states the action, its target, the scope it grants and what it cannot undo, with approve and deny equally reachable and no default focus on approve for destructive steps. After the decision, the prompt becomes a permanent row recording who decided, when, and the scope; it does not disappear. Offer remembered approvals only with an explicit scope and a visible way to revoke them.

### 6. Design failure and retry as states

Name the failing step, say whether anything partial was done, and offer the retry at the step level where the system supports it, otherwise the turn level. Distinguish a model error, a tool error, a permission denial and a timeout, because each has a different next action. Never retry a side-effecting action silently.

### 7. Disclose AI content and collect feedback

Mark generated content where it appears, in a way that survives copy, export and screenshots when the context calls for it. Show sources next to claims they support. Put feedback controls on the answer itself, capture the reason cheaply, and keep a path to a human where stakes are high. Read `references/agent-ui-patterns.md` for the detailed patterns.

### 8. Roll up cost with units

Show usage in units the user controls and understands: tokens, credits, money or time, each labelled, never a bare number. Roll up from the call to the turn to the session, with the same unit at each level, and show an estimate before an expensive action and the actual after. Say when a figure is an estimate. Where limits exist, show remaining quota and what happens at the limit.

## Anti-patterns

**Spinner with no name.** The user cannot tell a hang from work.

**Vanishing approval.** The prompt disappears on click, so the record of what was allowed is gone.

**Stop that only stops the display.** The interface says cancelled while the agent keeps acting.

**One generic error.** The user cannot tell whether to retry, rephrase or change a permission.

**Unlabelled totals.** A figure such as "12,408" with no unit or scope.

When an existing interface is too long to read inline, hand the read to the
`web-interface-reader` subagent and map its inventory onto the states in step 1.

## References

- `references/agent-ui-patterns.md`: read for the row anatomy, the state table, approval and failure layouts, disclosure and feedback patterns, the cost roll-up and a review checklist.
