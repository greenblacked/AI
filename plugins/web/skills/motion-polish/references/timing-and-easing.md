# Timing and easing

Read this when choosing a duration or curve for a specific element. All numbers are starting defaults to be tuned by feel and by the product's own tokens; none is a standard.

## Starting durations

| Element | Starting range |
| --- | --- |
| Press feedback, toggle, colour change | 100 to 160 ms |
| Tooltip, small popover, dropdown | 125 to 200 ms |
| Tab or segment change, toast in | 150 to 250 ms |
| Modal, drawer, large sheet | 200 to 350 ms |
| Exit of any of the above | Roughly 60 to 80 percent of the entrance |

If a transition feels slow, shorten it before changing the curve. Under about 100 ms most people read the change as instant; past about 400 ms a UI element starts to feel like it is making them wait.

## Choosing the curve

- Entering or responding to input: ease-out, quick start and soft stop, so feedback appears immediately.
- Moving or resizing something already on screen: ease-in-out, so it leaves and arrives smoothly.
- Fades and colour: plain ease or linear is acceptable; the eye forgives them.
- Avoid pure ease-in for anything the person is waiting on, since it begins slowly and delays the feedback.
- Continuous motion with no start or end (a spinner) is linear.

## Why the keywords disappoint

The built-in `ease-in`, `ease-out` and `ease-in-out` keywords are gentle on purpose. A custom cubic-bezier with a stronger ease-out (a faster first third) feels crisper at the same duration. Define two or three curves once as tokens (an out curve, an in-out curve, and optionally a springy one for rare expressive moments) and reuse them. Tune a curve in the browser's easing editor with the real element moving, not on a graph.

## Springs

A spring suits drag-release, snapping and anything whose speed on release should carry over. Keep bounce low in product UI; visible overshoot on a frequent control becomes noise. Use a spring only where the library or platform supports interruption that preserves velocity.

## Stagger

Offset each item by a small step (tens of milliseconds) and cap the total so a long list does not take a second to appear. Stagger entrances, not exits.

## Consistency check

List every transition in the area you changed with its duration and curve. Two similar elements with different values is a bug unless there is a stated reason.
