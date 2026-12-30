---
name: design-critique
description: "Run a facilitated design critique: state the question and the decision it feeds before showing anything, name the stage and out-of-scope feedback, present without defending, take turns so seniors speak last, phrase feedback as observation, effect on the user goal, then a question, keep critique apart from approval, and leave a record of decisions and owners. Use when planning or running a critique. Asks include \"how do I run a design crit\", \"our critiques turn into opinion fights\", \"set up a crit for async review\" or \"what feedback should I ask for on this design draft\". Not for a solo heuristic review of a screen (ui-ux-review), testing with real users (usability-test-plan), handing a design to engineers (design-handoff), a visual diff against a reference (visual-review), the team's meeting cadence (design-team-cadence) or a risk review of a spec (spec-premortem)."
allowed-tools: Read, Grep, Glob
---

# Design critique

A critique is finished when the group has answered the question the designer brought, the designer knows what to change or keep, and a written record says who owns each follow-up.

Critiques go wrong for reasons that have little to do with the design. With no question stated, people review whatever catches their eye, usually colour and spacing, while the structural doubt goes unspoken. When the most senior person speaks first, the rest agree or stay quiet. Feedback phrased as a solution ("make it a tab bar") hands the designer an answer to a problem nobody described. A session that doubles as sign-off turns every comment into a negotiation. And with no record, the same points return next week from people who were not there. This skill sets the frame before the work is shown, keeps the room's attention on the user's goal, and ends with something a person who missed the session can act on.

## Scope

Use for: planning a critique, facilitating one, repairing a critique habit that has turned into opinion fights, adapting a session for a remote or asynchronous team, and deciding what to ask feedback on at a given stage.

Do not use for: a solo heuristic review of a screen, which is `ui-ux-review`; testing with real users, which is `usability-test-plan`; the handoff of a finished design to engineers, which is `design-handoff`; comparing built output against a reference, which is `visual-review`; the team's meeting cadence, which is `design-team-cadence`; looking for the ways a spec could fail before it ships, which is `spec-premortem`.

## Workflow

### 1. State the question and the decision

Before anything is shown, the designer writes one question and the decision the answer feeds: "Does the checkout summary make the delivery cost findable before payment? We pick one of two layouts on Thursday." A critique with no decision behind it is a tour. If the designer cannot name the decision, the work is not ready for a group.

### 2. Name the stage and the out-of-scope feedback

Say what stage the work is at: exploring directions, converging on one, or refining details. Then say what feedback does not help now. Early on, typography and colour are out of scope; late on, reopening the whole concept is. Name the constraints that are fixed so nobody spends the session on them.

### 3. Present without defending

The designer shows the work in a few minutes: the user, their goal, what the design is trying to do, and the question. After that the designer listens and takes notes. Explaining a choice in reply to each comment turns critique into debate and teaches the room to stop speaking. Answer only a question of fact.

### 4. Take turns, seniors last

Go round the room one person at a time, the most senior or the most invested last. After the presentation, give everyone three minutes of silent writing in the three-part form before the first turn. A round-robin is what lets the quietest observation reach the table before it is overruled.

### 5. Phrase feedback as observation, effect, question

Each comment has three parts: what I see, what it does to the user's goal, and a question. "The price sits below the fold (observation), so a shopper may reach payment without seeing delivery cost (effect on the goal). What if it were visible earlier?" (question). Do not offer a solution as the comment and do not say "I like" or "I don't like"; taste tells the designer nothing they can test.

### 6. Separate critique from approval

Critique improves the work. Approval is a different decision, made by a named person against stated criteria, at another time. Say aloud that the session does not approve anything. When critique doubles as sign-off, designers defend instead of listen and reviewers hedge.

### 7. Keep to the time box

Set the time and keep it: for a 30-minute session, three to frame, five presenting, three of silent writing after the presentation, fifteen in turns, three to read back what was heard and one to close; for 45 minutes, add the time to the turns. If the question is unanswered when time ends, record that rather than extending.

### 8. Write the record

Within a day, the designer or a named note-taker sends a short record: the question, the decisions made, the owner and date of each follow-up, and the open questions with someone assigned. The designer, not the room, decides which feedback to act on, and says so in the record.

### 9. Remote and asynchronous variant

Share the work and the written question in advance. Collect comments in a shared document or on the file, each in the three-part form, with a deadline. Reviewers write before reading others' comments, so seniors do not anchor the thread. Close with a short live call only for the comments that conflict.

## Anti-patterns

**The senior voice decides.** The most senior person speaks first and the room converges on it.

**Solution-dumping.** Comments arrive as fixes, so the designer gets answers and no problems.

**Design by committee.** Every comment is folded in, and the result serves nobody's question.

**Critique as sign-off.** The session also approves, so the work is defended instead of improved.

**No record.** Nothing is written down, and the same points return from people who were absent.

**No question.** The work is shown with no question, so the session reviews surface details.

## References

- `references/critique-formats.md`: read for session formats by stage and group size, a one-page brief for the designer, the agenda with time boxes, a facilitator's script, sentence frames for feedback, the remote variant in detail and a record template.
