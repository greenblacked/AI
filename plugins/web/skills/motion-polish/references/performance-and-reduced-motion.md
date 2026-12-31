# Performance and reduced motion

Read this when an animation stutters, when choosing between CSS and a script library, or when wiring reduced motion.

## What is cheap

Changes to `transform` and `opacity` can be handled by the compositor, away from layout and paint, and usually stay smooth even when the main thread is busy. Most other properties trigger layout, paint or both on every frame.

| Want | Prefer |
| --- | --- |
| Move | `transform: translate` instead of top, left or margin |
| Resize | `transform: scale` where distortion of contents is acceptable; otherwise a short layout animation on a small subtree |
| Show or hide | opacity, optionally with a small transform |
| Shadow change | fade a pseudo-element that already has the shadow |
| Height auto reveal | a grid row transition from zero to one fraction, or measure then animate transform; test it on a slow device |

## Traps

- Animations driven by a script every frame run on the main thread. A busy page drops frames in them while CSS transitions on transform stay smooth. Prefer CSS or the platform animation API for simple cases, and reserve script-driven motion for physics, gesture tracking and sequences CSS cannot express.
- Promoting an element to its own layer (the `will-change` hint) helps only briefly before and during an animation; leaving it on many elements costs memory. Add it just before the animation, remove it after.
- Animating a blur filter over a large area is costly on mobile; keep radius small or avoid it.
- A sticky or fixed element with a large backdrop filter can make every scroll frame expensive.
- Blurry text during a scale: avoid animating text at fractional scales, or finish at whole-pixel positions.

## Measuring

Record the browser's performance panel with CPU throttled and watch the frame row during the transition. Long frames and repeated layout entries point at the property to change. Check on a real mid-range phone before calling it fixed.

## Reduced motion

Read the user's system preference through the `prefers-reduced-motion` media query. Policy that works as a default:

- Slides, zooms, parallax, spinning and bouncing: replace with a fade or an instant change.
- Opacity and colour changes that confirm state: keep, shortened if they are long.
- Auto-playing or looping motion: stop, or start paused with a control.
- Anything a script drives: read the same preference in script and apply the same policy.

Apply it at the base-style or token level (set duration tokens short and disable transform-based movement) so new components inherit it. Test by turning the operating-system setting on, not by editing a media query in devtools alone. Flashing content and the conformance report are the job of `accessibility-audit`.
