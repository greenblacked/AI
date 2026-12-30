# Reuse before building, theme by tokens

New components are the largest source of drift: each one is another place that must follow the next theme change. The cheapest component is one that already exists.

## Contents

- The ladder
- Theming by tokens
- When building is right
- Checks before merge

## The ladder

Climb in order and stop at the first rung that meets the requirement.

1. Use the existing component as it is, with its documented props and variants.
2. Set tokens. Most libraries expose colours, radii, spacing, type and motion as variables or a theme object; change those at the theme level, not on the one screen that needed it.
3. Use the documented extension points: slots, render props, class or style overrides that the library supports, composition of its parts.
4. Wrap the component in one place and use the wrapper everywhere, so the exception has one owner.
5. Copy the component's source into the project only when the library supports that route, and record the version copied from, so upgrades can be compared.
6. Build a new component.

Write down which rung was reached and why the one above failed, in the pull request or the design notes. "It looked different in the mock" is a reason to change tokens, and rarely a reason to climb.

## Theming by tokens

- Express every brand decision as a role token (step 3) and map the library's variables onto those roles in one file, so a theme change touches that file only.
- Do not override a library component's internal class names or private selectors. They change between releases and the override breaks silently.
- Define every theme's values for the whole mapped set, and run the contrast gate (step 7) on the library's components in each theme, because defaults were tuned for the library's own palette.
- If an override needs more than a few declarations, the requirement probably belongs in a new token or a wrapper.

## When building is right

- No existing component has the behaviour: keyboard model, states, or data shape.
- The library's component cannot meet an accessibility need that the wrapper cannot fix.
- The component is core to the product and its owner will maintain it.

A new component then needs: tokens only and no raw values, every state from the state-layer rule in step 5, a keyboard and focus model, and an entry in the component documentation.

## Checks before merge

- Search the project and the library's component list for a name and a purpose match, not just a name.
- The diff adds no raw colour, size or duration outside the token file.
- The component renders in every theme and passes the contrast table.
- If it duplicates an existing component more than half the way, merge them or say why not.
