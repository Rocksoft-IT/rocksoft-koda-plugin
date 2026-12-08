<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: Hide the rs-result block in the Claude desktop app too

**Plan**: context/changes/rs-result-hidden-in-desktop-app/plan.md   **Scope**: increment 1 (phases 1-2)   **Date**: 2026-12-02
**Round**: 1   **Verdict**: APPROVED   **Findings**: 2

Base: `origin/main` (local `main` is stale; diff taken against `origin/main...HEAD`). Fast-path is not in use; not bug mode (no `**Mode**: bug` marker). Code part of the diff is 2 files (`hooks/register.tsx`, `tests/register.test.tsx`, about 120 changed lines): reviewed directly, no evidence subagents.

## Verdicts
| Dimension | Verdict |
|---|---|
| Plan Adherence | PASS |
| Scope Discipline | PASS |
| Safety & Quality | PASS |
| Architecture | PASS (no `context/architecture/model.c4`; gate not applicable) |
| Pattern Consistency | PASS |
| Success Criteria | PASS (Manual rows pending) |

## Plan classification
- In plan and diff: `hooks/register.tsx`, `tests/register.test.tsx`, `README.md`, `USAGE.md`, `context/foundation/tech-stack.md`, both manifests. All match the planned intent.
- In diff, not in plan: none outside `context/changes/` bookkeeping.
- In plan, not in diff: none. `hooks/hooks.json`, `types`, `.mcp.json`, `skills`, `docs/flow-contract.md` are untouched (checked against `origin/main`).

## Automated criteria (run locally)
| Row | Result |
|---|---|
| 1.1 `claude plugin test .` | PASS, 12 pass / 0 fail |
| 1.2 `claude plugin validate .` | PASS (warnings only: marketplace manifest in folder, hooks module note) |
| 1.3 no `isLocal`/`isInteractive`/`surface` in `hooks/register.tsx` | PASS |
| 1.4 gate tests removed | PASS |
| 1.5 new tests fail on 0.8.0 module | PASS, re-proved in a throwaway worktree (0.8.0 `register.tsx` from `origin/main`): the 3 new tests fail, 9 fail in total because the old gate blocks every test now booted without a surface; the 3 "ordinary JSON / status-only / blocked" tests that pass there are the ones that expect nothing hidden |
| 1.6 / 2.5 protected files unchanged | PASS |
| 2.1 manifests both 0.8.1 | PASS |
| 2.2 README/USAGE version lines, no `0.8.0` left | PASS |
| 2.3 old wording gone | PASS; also grepped for other "local session"/"lokaln"/"interactive" wording outside `context/`: none relevant |
| 2.4 validate + test | PASS |

Build: none (no compile step per tech-stack); the plugin test and validate are the build gate. No SKIPPED checks.

## Findings
### F1 — Pending manual rows need a human
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Success Criteria
- **Location**: plan.md Progress 1.7, 2.6, 2.7
- **Detail**: 1.7 (desktop-app behaviour), 2.6 (AC-05, a real `claude -p` / SDK run with the plugin installed) and 2.7 (AC-06, marketplace install at 0.8.1) cannot be run in this environment. 1.7 is covered in a stand-in terminal by the new tests (session started with no surface and `isInteractive: false`, surfaces terminal/desktop/vscode/mobile, all four fence forms, toggle, blocked/questions visible); the real desktop app is not observed. The plan keeps 2.6 and 2.7 as release gates for a human before merge.
- **Fix**: none in code; human runs the QA brief checks before merging.
- **Decision**: ACCEPT — plan states these are manual release checks.

### F2 — Over-long wrapped line in tech-stack.md
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Pattern Consistency
- **Location**: context/foundation/tech-stack.md:13
- **Detail**: The reworded line runs past the file's 80-column wrap (`... editor) (\`hooks/hooks.json\`, \`hooks/register.tsx\`,`). Cosmetic; content is correct and in English.
- **Fix**: rewrap the paragraph (cosmetic, in `context/`, so not a review-time prose fix).
- **Decision**: ACCEPT — cosmetic only.

## Behaviour check of `hooks/register.tsx` (read against the plan's Critical Implementation Details)
- Gate removed: `session.start` always registers `/rs-result`; `ui.render` returns `next(e)` unchanged on `isSummary` or shown mode, otherwise only rewrites `props.text`. Fails open.
- Fences: `FENCE_OPEN` captures any language plus info; `CANDIDATE_LANG` admits none, `json`, `jsonc`, `json5`, `rs-result`; every other fence is kept whole with its closing fence skipped (so a `python` block holding an rs-result-looking body is kept and cannot desync the next block). Test 3 asserts this, including the bare-then-rs-result case.
- Streaming: named `rs-result`, or `"skill"`/`"status"` present, or an empty JSON-language fence is hidden; an unclosed bare fence (including empty and `{`) is shown. Asserted for three prefixes.
- `needsClient` unchanged: `blocked` and non-empty `questions` stay visible (existing test kept).
- Nothing reads stored messages or model input.

## Guards
- `manual-pending`: 1.7, 2.6 (AC-05), 2.7 (AC-06).
- Lifecycle note (no guard): `change.md` is still `implementing` and the Increments row `in-progress` although every Automated row is `[x]`; this review leaves both untouched (`impl_reviewed` is written only when status is already `implemented`). The orchestrator or rs-implement closes that transition.
- Review ran in the existing increment worktree under `.worktrees/`; the worktree path named in the task did not exist.
