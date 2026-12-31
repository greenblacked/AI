---
paths:
  - "**/*.css"
  - "**/*.scss"
---

# Product motion

Loads when a stylesheet is read or edited. These are the floor rules of the
`motion-polish` skill, which holds the reasoning and the starting values.

- Name the properties a transition covers. `transition: all` also animates layout
  properties that are added later, which drops frames and is hard to trace.
- Animate `transform` and `opacity`. Animating width, height, top, left, margin or
  box-shadow forces layout or paint on every frame.
- Use the duration and easing names the design system already defines before adding a new
  value.
- Keep product motion at 300 ms or less unless a larger surface or distance needs more.
- Answer movement with a `prefers-reduced-motion: reduce` branch that swaps it for a fade
  or an instant change.
- Do not scale an element in from 0; start near 0.95 with opacity.
