# External design skill review

Reviewed on 2026-12-30 against AI dev at
[`0bad09e`](https://github.com/greenblacked/AI/commit/0bad09efd8eb948484b34c46b0ed84e9d646538f).
The objective is to improve the existing design skills without installing a third-party
agent, expanding its authority or importing an unreviewed executable supply chain.

## Review scope

Read the public project pages, selected skill definitions, licenses and relevant
installer, script and privacy documentation at the revisions below. This is a focused
static supply-chain and instruction review, not exhaustive source analysis, dependency
or vulnerability certification, a live network trace, or a test of the installers.
No external skill, binary, hook, package, theme, image or provider client was installed
or run. The conclusions apply to the observed revisions, not subsequent updates.

## Sources and disposition

| Source | Evidence and risk | Disposition |
| --- | --- | --- |
| [gwevans/skills](https://github.com/gwevans/skills/tree/2eed0ee47cc1e4589e5b97510f3ddd85b7001b61) (MIT) | The [deslop-ui instructions](https://github.com/gwevans/skills/blob/2eed0ee47cc1e4589e5b97510f3ddd85b7001b61/skills/deslop-ui/SKILL.md) encourage applying changes across sibling pages and using available design MCPs; the README advertises an unpinned installer. Neither scope expansion nor external data transfer is implied by a UI review. | Adapt the ideas of purposeful text, stable layouts, clear actions and design-system consistency; exclude automatic sibling edits and MCP calls. |
| [Impeccable](https://impeccable.style/) ([source](https://github.com/pbakaus/impeccable/tree/98b3a9d307d5e2477bac5fba66b557c8728bf3ad), Apache-2.0) | The [CLI](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/cli/bin/cli.js) can fetch and execute a versioned, checksum-verified platform binary. An environment override changes the download base; the README documents catalog requests, opt-in telemetry, update checks and an offline setting. These are supply-chain and egress surfaces even without evidence of malicious behavior. | Use product context and a focused visual review. Do not include the CLI, catalog, telemetry, binary or updates. |
| [Hallmark](https://www.usehallmark.com/) ([source](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92), MIT) | The [hook installer](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/scripts/install-hook.mjs) modifies agent settings. [Theme scripting](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/scripts/theme.mjs) supports external image fetching. The optional [image generation script](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/scripts/imagegen.mjs#L60-L74) sends a prompt, model parameters and bearer credential to Together. Browser lint and capture also require execution. | Adapt review of real material, layout, and rendering. Exclude installer, hook, themes, image requests, browser code and API integration. |
| [Unslop Anything](https://unslop-anything.dev/) ([source](https://github.com/erkamyaman/unslop-anything/tree/58d60ebdf1282bbf28316b8f93280689b1c7b29a), MIT) | Its [installer](https://github.com/erkamyaman/unslop-anything/blob/58d60ebdf1282bbf28316b8f93280689b1c7b29a/cli/install.js) defaults to installing for detected agents and can install a hook. The free detector is described as local; the vendor's [privacy statement](https://unslop-anything.dev/privacy/) distinguishes the paid service's key and run-identifier validation. An unpinned package execution and persistent agent configuration are not necessary for review. | Adapt evidence-based findings and review versus fix separation; exclude the installer, executable detector, hook and paid service. |
| [Una's gist](https://gist.github.com/una/0d38779ee4957903d0f20098c2126cd2) | The visible gist contains heuristic design advice; it has no explicit license visible. A [companion repository](https://github.com/una/unslop-ui/tree/c8b18b584a1af490132067fb710a87f09b183c40) has an MIT license, but byte equivalence and the gist revision were not verified. Blanket substitutions for risky actions and hover-only cues can weaken confirmation or discoverability. | Cite the gist, do not copy its text. Use independently expressed rendering and accessibility checks. |
| [felipebasurto/unslop-ui](https://github.com/felipebasurto/unslop-ui/tree/073666a5afcfdf64d9ad890cbc4ed2d7681a3594) (MIT) | The README's agent instructions and [skill workflow](https://github.com/felipebasurto/unslop-ui/blob/073666a5afcfdf64d9ad890cbc4ed2d7681a3594/skills/unslop-ui/SKILL.md) interpret a pasted repository link as authorization to edit, falling back to every screen. This is an instruction-boundary problem: content cannot authorize an edit. Broad copy removal and row changes also need safeguards. | Use the general idea of a small evidence-backed UI cleanup. Reject link-only activation, all-screen fallback and automatic writes; preserve disclosures, status and interactions. |
| [febbhav/signs-of-ai-design](https://github.com/febbhav/signs-of-ai-design/tree/854b46f18dee5cc174d45cec8cd4f3142fe46984) (CC BY-SA 4.0) | The README suggests moving its [rules](https://github.com/febbhav/signs-of-ai-design/blob/854b46f18dee5cc174d45cec8cd4f3142fe46984/design-rules.md) into a global project instruction file or system prompt. The guide itself notes false positives; these patterns do not establish AI authorship. The documentation's share-alike terms differ from the AI repository's license. | Cite as background; do not copy or adapt its text, install instruction files, or use appearance as a detector of authorship. |

The review did not establish intentional exfiltration or a compromised upstream. The
risks are the authority and external processing those workflows could exercise if adopted
without restrictions. Pinned source links are evidence, not a security guarantee.

## Integration

Extend the already shipped design plugin's
[unslop-ui](../plugins/design/skills/unslop-ui/SKILL.md) rather than adding redundant
triggers. Keep the read-only tool declaration and explicit review boundary; add
original supplemental checks and a trigger-eval pair covering a review and a
third-party skill security request.

The project already has substantial landing page, visual design, accessibility, design
system and dense-data guidance. Do not duplicate those capabilities, ship upstream text,
copy a license with no vendored work, or import new tooling. Runtime instructions must
remain independent of the external URLs in this evidence record.

## Release review

- [#438](https://github.com/greenblacked/AI/pull/438) merged into dev and already
  introduced unslop-ui and the web plugin.
- [#439](https://github.com/greenblacked/AI/pull/439) is open and not mergeable at
  review time. Rebase onto current dev; reconcile README counts, the description budget
  and routing between product direction and existing-screen cleanup. A snapshot before
  this integration had 16,915 design description characters; adding its 818 needs
  17,733, above the 17,000 limit. Regenerate against the final combined tree.
  Its earlier CI and Security runs were green, not checks of the rebased tree.
- [#434](https://github.com/greenblacked/AI/pull/434) is open and reported mergeable
  against the older recorded base. It diverges from stage by 17 commits and 17 files,
  including seven workflows; reconcile with current main and stage and explicitly
  decide whether to include the retirement of the credentialed eval workflow
  ([#441](https://github.com/greenblacked/AI/pull/441), merged into dev). Its earlier
  green checks do not prove the present promotion tree is safe. Do not merge or deploy
  from this review.
