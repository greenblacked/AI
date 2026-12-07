# Getting started with AI skills and agents

You have found a library of skills and subagents for coding agents, and you are not sure
where to begin. What follows is the short route: what the pieces are, what to install first,
which model to use for which job, and how to keep yourself in charge of the result. It
describes how this repository works, so every repository path below exists in it.

## What the pieces are

- A **skill** is a Markdown procedure. You do not call it. You describe what you are
  doing, and the skill whose `description` matches your request loads itself. The value is
  the ordering and the checks it adds, not general advice. [Writing a skill](writing-skills.md)
  has the contract.
- A **subagent** is a separate model instance with its own context window and its own
  tool allowlist. It does bulky reading, such as a CI log or a Terraform plan, and hands
  back a short report. [When a subagent is the right tool](writing-agents.md#when-a-subagent-is-the-right-tool)
  has the decision rule.
- A **command** is a prompt that runs only when you invoke it by name, usually with an
  argument. [When a command beats a skill](writing-commands.md#when-a-command-beats-a-skill)
  says when that is the right shape.

## Start small

Install one plugin, not all of them. Every description a plugin ships stays in your agent's
context for the whole session. The runtime caps that listing at about 1% of the context
window and, past the cap, silently drops the descriptions of the skills you use least.
`coding` is already over the default budget on its own: only `personal`, `iac` and
`toolchain` fit it, so raise the budget before your first task, not after.

```shell
/plugin marketplace add greenblacked/AI
/plugin install coding@greenblacked-ai
/reload-plugins
```

Then add this to `~/.claude/settings.json` and restart the session:

```json
{ "skillListingBudgetFraction": 0.55 }
```

The figure covers the whole marketplace with a little headroom, and anything smaller
silently drops the difference. Run `/doctor` to see what the listing costs in your session
and confirm nothing is dropped. The [README's Install section](../README.md#install) holds
the current figure, and `scripts/check_listing_budget.py` fails when it goes stale.

Now describe a real situation, such as "review this diff" or "this test fails only in
CI", and watch which skill loads.

Good first skills in `coding`: `code-review`, `debugging`, `change-discipline`,
`test-design`, `agent-delegation` and `agent-instructions`. In the `security` plugin, try
`security-review` and `secret-rotation`.

## Choose the model by the job

Different jobs reward different models. This repository's own loop splits the work like this:

| Job | Model |
| --- | --- |
| Surveying a codebase (`explorer`) | Haiku 5.5 |
| Settling a claim against sources (`investigator`) | Opus 5.5 |
| Implementation | Sonnet 5.5 |
| Review | Opus 5.5 |
| Security review | Fable 5.2 |

That is what the agents under `.claude/agents/` declare, and the table in
[How I work with agents](../README.md#how-i-work-with-agents) shows it; if the models move on, that table is the checked source, not this page. You can run Claude
Code with other models, and use other tools; [Other tools](../README.md#other-tools) says
which load these skills.

Keep the reviewer separate from the writer. A reviewer with no editing tools, working on a
fresh context, returns a verdict and not a fix, so it cannot quietly rewrite what it was
asked to judge and it has not inherited the author's reasoning.

## Verify, do not trust

An agent saying the tests passed is a claim, not a result.

- Run the project's own gates yourself: tests, linters, validators. Here that is
  `make validate`, `make catalogue` and `make test`.
- Ask for a review on a fresh context before you merge anything that matters.
- Check a claim of fact against its source. A skill in this repository once asserted that a
  `kubectl drain` flag skipped graceful shutdown, and the source said otherwise; the
  verify loop exists because of it.

## Keep secrets out

- Do not paste tokens or `.env` contents into a prompt. Anything you paste may be logged,
  summarised or sent to a tool.
- If something leaks, rotate it first. The `secret-rotation` skill in `security` sets out
  the order.
- If a secret reached a commit, the `git-history-purge` skill in `devtools` covers removing
  it from history. Rotation still comes first, because a pushed secret is already exposed.
- Keep secrets in your CI system's variables, not in the repository.
- Read what a hook does before you merge it into your settings. Hooks run with your
  permissions. The project kits here ship them as opt-in templates, so nothing runs until
  you add it.

## Stay in charge

You decide what to build, you read the diff, and you approve the merge. Agents help with
the middle.

- Give an agent a bounded task with a check it can fail, such as "make this test pass
  without touching the others", rather than "improve the code".
- Start with read-only agents, the ones with no editing tools, and move to agents that can
  write once you trust how they behave on your code.
- Read `agent-delegation` and `agent-instructions` before you write your own instructions
  or hand work to a subagent.

## Your first hour

1. Install `coding`, run `/reload-plugins`, set `skillListingBudgetFraction` to `0.55` in
   `~/.claude/settings.json`, and run `/doctor` to check the listing cost.
2. Ask for a review of a small change you already made, and read what `code-review` asks
   for.
3. Hit a real bug and describe it. See whether `debugging` loads and what evidence it asks
   you to collect.
4. Run your project's own tests and linters yourself after every change an agent makes.
5. Try one read-only subagent on a log or a plan you would otherwise read yourself.
6. Install `security` if you handle credentials, and read `secret-rotation` before you
   need it.
7. Read [Using the skills](using.md) for installing in other tools and for what to do when
   a skill does not fire.
