# Hide the rs-result block in the Claude desktop app too — Plan Brief
Plan: `context/changes/rs-result-hidden-in-desktop-app/plan.md` · issue text: `change.md` (issue #24)

## What & why
0.8.0 of the hiding module still shows the `json rs-result` block in the Claude desktop app. Two defects in `hooks/register.tsx`: a session-start gate (`isInteractive && surface !== null`) that the SDK-driven desktop app fails, and a fence recognizer that accepts only `json`-labelled fences. The fix removes the gate, widens the fences, updates tests and docs wording and releases 0.8.1.

## Starting point
`hooks/register.tsx:67-92` carries the gate, `:7` the narrow `FENCE_OPEN`; 11 tests pass under `claude plugin test .` (claude 2.1.333); version `0.8.0` in both manifests, README and USAGE.

## Desired end state
Block hidden on every surface under every fence variant; other code and `blocked`/`questions` blocks visible; `/rs-result` registered at every session start; docs say "wherever a surface draws"; 0.8.1 everywhere.

## Complexity
LOW. One small module with a tested reference implementation in the issue, but seven files (module, tests, three docs, two manifests) and a release step, so not TRIVIAL. Skipped: rs-research (skipped (Jev p=0.10); the issue is spec-complete and the code is one file), rs-frame (Jev unsure p=0.60, decided Auto: the cause is stated and I verified both defects in the code at `hooks/register.tsx:7` and `:67-92`, so framing would only repeat that check).

## Key decisions made
| Decision | Choice | Why | Source |
|---|---|---|---|
| Research step | skipped | `needs_research` answered no | Jev (p=0.10) |
| Framing step | skipped | Jev unsure; both causes confirmed in the code and the issue carries failing-test evidence | Auto |
| Areas | A1 hooks-module: the whole issue, builds on none | cut as given | Orchestrator |
| Path | full chain, not fast path | issue touches more than 5 files | Orchestrator |
| Code basis | the issue's reference implementation, adapted to the file's style | tested 12/12 per the issue | Issue |
| Gate | removed entirely, decided per `ui.render` | `ui.render` fires only where a surface draws; no dependence on unverified desktop session values | Issue |
| Empty unclosed fence | hidden only for JSON-language fences, bare shown | required by AC-02 once bare fences are candidates (`hooks/register.tsx:33` would hide it) | Issue |
| Tests | replace the two gate tests (`tests/register.test.tsx:88-98`) with three, keep nine; extend `boot` to attach a surface after start | scope item 5; adapt to the kit's real API | Issue |
| Docs wording | `README.md:10` and `tech-stack.md:13` reworded; `USAGE.md` version line only (it has no module wording) | grep of all three | Auto |
| Increments | one, two phases (code+tests, docs+version); `User-visible: yes` | one area, one deployable unit; the PR waits for a human who runs AC-05/AC-06 | Auto |
| Release checks | AC-05 (`claude -p` run) and AC-06 (marketplace install) as Manual rows | cannot run in an autonomous run | Issue |
| Checks | `claude plugin test .` and `claude plugin validate .` as Automated rows, plus red-first proof against `main`'s module | CLI works locally | Auto |
| Untouched files | `hooks/hooks.json`, `types/`, `.mcp.json`, `skills/`, `docs/flow-contract.md` | issue constraints | Issue |

## Scope
In: `hooks/register.tsx`, `tests/register.test.tsx`, `README.md`, `USAGE.md` (version), `context/foundation/tech-stack.md`, both plugin manifests (version). Out: rs-skills contract and Stop hook, bundle tooling, other hidden content, Codex support, what `-p`/SDK runs receive.

## Architecture / Approach
Per-render decision in `ui.render` on `AssistantMessage`; a generic fence scanner keeps every non-candidate fence whole and hides candidates (none, `json`, `jsonc`, `json5`, `rs-result`) by name or content, with streaming rules for unclosed fences.

## Increments at a glance
| # | Delivers | Depends on | User-visible | Key risk |
|---|---|---|---|---|
| 1 | Fixed module, tests, docs, 0.8.1 | — | yes | real desktop/`-p`/marketplace behaviour not verifiable here |

## Phases at a glance
| Phase | Increment | Delivers | Key risk |
|---|---|---|---|
| 1 | 1 | Module and 12 tests | test kit API for attaching a surface after start |
| 2 | 1 | Docs wording and 0.8.1 | none |

## Open risks & assumptions
- The exact `session.start` values in the desktop app and the exact fence the model wrote are unobserved; both fixes cover either case.
- AC-05 and AC-06 are Manual and gate the merge.
- A session open during the 0.8.0 install needs `/reload-plugins` or a new session.

## Success criteria (summary)
12 tests pass, validate passes, new tests red on the 0.8.0 module, no gate left in the code, both manifests 0.8.1, docs reworded.
