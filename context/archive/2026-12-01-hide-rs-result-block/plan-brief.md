# Hide the rs-result JSON block locally — Plan Brief
Plan: `context/changes/hide-rs-result-block/plan.md` · issue text: `change.md` (issue #21)

## What & why
Clients running rs-* skills in a local Claude Code session see a raw `json rs-result` block after every reply. The block is needed by server runs and the next iteration, not by the reader. `rocksoft-koda` gets a hooks module that hides it from the local transcript only, plus `/rs-result` to show or hide it.

## Starting point
Plugin is Markdown and JSON only, version `0.7.0` in both manifests, README in Polish, no tests, no `hooks/` or `types/`. The issue ships a tested reference implementation (11/11, `claude plugin validate` passes). The local `claude` CLI (2.1.333) has `plugin validate` and `plugin test`, so the module is checkable here; marketplace install and other hosts are not.

## Desired end state
Block hidden locally with `Status:` kept; `blocked` or open-`questions` blocks and ordinary JSON stay visible; `/rs-result` toggles; `-p`/SDK, stored message and model input unchanged; README and `tech-stack.md` updated; `0.8.0` in both manifests only after the marketplace check.

## Complexity
LOW. First code in the repo, but one small module with a given reference and an obvious file layout; the one real design question is how to gate the version bump. Skipped: rs-research (Jev p=0.29, the issue is spec-complete and the repo is a handful of files), rs-frame (Jev p=0.19, the issue states an outcome and scope, not a cause).

## Key decisions made
| Decision | Choice | Why | Source |
|---|---|---|---|
| Research step | skipped | `needs_research` answered no | Jev (p=0.29) |
| Framing step | skipped | `needs_framing` answered no | Jev (p=0.19) |
| Areas | A1 hide-rs-result: the whole issue, builds on nothing | cut as given | Orchestrator |
| Basis of the code | the issue's reference implementation, same behaviour and file layout (`hooks/hooks.json`, `hooks/register.tsx`, `types/index.d.ts`) | tested 11/11 per the issue | Issue |
| Tests | `tests/register.test.tsx`, one test per listed behaviour, run by `claude plugin test .`; adapt to the kit's real API if it differs | the issue gives behaviours, not test source; the CLI runs `*.test.tsx` | Auto |
| Manifest change | `"types": "./types/index.d.ts"` added to `.claude-plugin/plugin.json` only; Codex manifest version-only | issue open question (types) and non-goals (Codex) | Issue |
| Version-bump gating (FR-008) | separate stacked increment 2 holding only the version lines (both manifests, README, USAGE) and the Manual rows AC-06 and AC-08; increment 1 leaves the version at 0.7.0 | AC-06/AC-08 cannot run autonomously; a user-visible increment's PR waits for a human, so merging it is the release decision; increment 1 alone does not release (assumed: clients update on a version change) | Auto (decision-to-verify) |
| Increments | 2, linear (2 depends on 1), both `User-visible: yes` | module changes what the client sees; the bump is the release | Auto |
| Docs | README (Polish): what is hidden, local and display-only, `/rs-result`, structure tree; `tech-stack.md`: code, `claude plugin validate/test`; `USAGE.md` only gets the version line | issue scope item 5 names README and tech-stack | Issue |
| Checks | `claude plugin validate .` and `claude plugin test .` as Automated rows; real-session, marketplace and other-host checks Manual | the CLI exists locally (2.1.333); the rest needs hosts a run cannot reach | Auto |
| Visibility rules and flicker | `blocked` or non-empty `questions` stay visible; streaming flicker accepted; toggle kept as must-have | FR-002, issue open questions | Issue |
| License for the new code | no license added | open question in the issue; out of the requested scope | Auto |
| Untouched files | `.mcp.json`, `skills/`, `docs/flow-contract.md`, marketplace files, manifest descriptions | issue constraints | Issue |

## Scope
In: `hooks/`, `types/`, `tests/`, `.claude-plugin/plugin.json` (`types`, version), `.codex-plugin/plugin.json` (version), `README.md`, `USAGE.md` (version line), `context/foundation/tech-stack.md`. Out: the rs-skills contract and Stop hook, bundle tooling, Codex support for the module, a separate plugin, anything but the `rs-result` block.

## Architecture / Approach
A `ui.render` handler on `AssistantMessage` rewrites only the drawn text through a line-based fence scanner; a `session.start` handler enables it for local interactive sessions and registers `/rs-result`; the shown/hidden mode is plugin state. Everything else passes through `next(e)`, so errors fail open.

## Increments at a glance
| # | Delivers | Depends on | User-visible | Key risk |
|---|---|---|---|---|
| 1 | module, types, tests, README, tech-stack | — | yes | the `claude-code` API or test kit differs from the reference |
| 2 | version 0.8.0 plus the release gate rows | 1 | yes | bump merged before AC-06 passes |

## Phases at a glance
| Phase | Increment | Delivers | Key risk |
|---|---|---|---|
| 1 | 1 | hooks module, types, manifest `types` key, tests | a block wrongly hidden (e.g. a `blocked` one) |
| 2 | 1 | README and tech-stack | wording claims more than the module does |
| 3 | 2 | version bump, Manual gate rows | manual rows not run |

Prerequisites: none.

## Open risks & assumptions
- decision-to-verify: the version bump is gated by a human merge of increment 2's PR, not by the pipeline; Manual rows 3.5 (AC-06) and 3.6 (AC-08) stay `manual-pending`, and the PR must not be merged until AC-06 passes.
- decision-to-verify: assumes installed clients update only on a version change, so increment 1 merged alone does not reach them.
- Not verified here: that a module loads from a marketplace-installed plugin, that `modules` coexists with the existing manifest, that Codex and Claude chat ignore it (AC-06, AC-08).
- The `claude plugin test` kit API is not documented in the issue; the implementer adapts the test code and keeps the behaviours.
- Open in the issue, left open: license of the new code; whether FR-002 can be relaxed.

## Success criteria (summary)
Automated: files exist, `hooks.json` and manifest wiring correct, `claude plugin validate .` and `claude plugin test .` pass, protected files unchanged, docs mention `/rs-result`, versions equal `0.8.0` in increment 2. Manual: AC-01/02/07 in a real session, README readable, AC-06 and AC-08 before releasing.
