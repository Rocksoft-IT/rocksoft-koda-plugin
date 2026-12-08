<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: OpenAI directory package

**Plan**: context/changes/openai-directory-package/plan.md   **Scope**: increment 1 (phases 1-4)   **Date**: 2026-12-08
**Round**: 1   **Verdict**: APPROVED   **Findings**: 3

## Verdicts
| Dimension | Verdict |
|---|---|
| Plan Adherence | PASS |
| Scope Discipline | PASS |
| Safety & Quality | PASS |
| Architecture | PASS (no `context/architecture/model.c4`; gate not applicable) |
| Pattern Consistency | PASS |
| Success Criteria | PASS |

## Evidence
Diff `1fd4014...HEAD`: 14 files, all in the plan's file set (changed-file filter of criterion 4.4 prints only `context/` and `scripts/` paths, both allowed). Code is one Python module (480 lines) plus its tests (297 lines); reviewed directly, no subagents (single code module plus tests).

Automated criteria run locally (round 1):
- `python3 -m unittest discover -s scripts/tests`: 35 tests OK.
- `python3 -m unittest discover -s hooks/tests`: 61 tests OK (matches baseline).
- `claude plugin test .`: 12 pass, 0 fail (matches baseline).
- `claude plugin validate --profile directory --strict --json .`: findings `['ICON_MISSING']` only (matches baseline).
- `scripts/build-openai-package.sh --out-dir <tmp>`: exit 1, two problems naming `assets/logo.png` and `assets/icon.png`, no ZIP written.
- `git check-ignore -q dist/x.zip`: ignored. Hooks/skills/types/tests/.mcp.json/marketplace/.agents identical to base; Claude manifest diff is exactly the version line.
- No `0.10.0` left in README, USAGE or either manifest.
- Extra proof beyond the plan: a `git archive HEAD` copy with generated 64 px PNG logo/icon builds successfully; the ZIP holds 16 entries (manifest, `.mcp.json` with the OAuth block, `LICENSE`, `README.md`, `assets/*`, `skills/**`), no `hooks` path; repository `.mcp.json` unchanged (no `extensions`). Confirms the real `skills/` tree passes the excluded-segment check.
- Manual 4.5 (guide usable without the issue): the guide in `docs/openai-submission.md` covers prerequisites, build, failure output, OAuth injection and why, reviewer credentials, domain challenge, data residency, version bump and doc links; reads self-contained. Left `[ ]` for the human; reviewer judgement is positive.

## Findings
### F1 — Review test cases name tools not present in this repository
- **Severity**: OBSERVATION
- **Impact**: MEDIUM
- **Dimension**: Plan Adherence
- **Location**: `.codex-plugin/plugin.json` (`extensions["com.openai"].review.test_cases.positive`)
- **Detail**: `list_my_issues`, `get_decision_context`, `decide_increment`, `explain_run`, `resume_run` come from the issue draft and cannot be checked against the MCP server here. Recorded as a deliberate trade-off (plan-brief Key decisions, "Tool names in review cases"); the guide lists the check as prerequisite 5.
- **Fix**: Verify against the server's tool list before submitting.
- **Decision**: ACCEPT — brief Key decisions row "Tool names in review cases".

### F2 — OAuth block lives only in the generated package, not in the repository `.mcp.json`
- **Severity**: OBSERVATION
- **Impact**: MEDIUM
- **Dimension**: Safety & Quality
- **Location**: `scripts/openai-mcp-auth.json`, `scripts/build_openai_package.py:364`
- **Detail**: Deliberate (consult in the brief): neither client was verified to act on the key at sign-in, and installs must not change. If OpenAI requires the submitted package to equal the public repository, the block would have to move into `.mcp.json` after a sign-in check in both clients. Pinned by a unit test.
- **Fix**: None now; revisit if the portal rejects the divergence.
- **Decision**: ACCEPT — brief Key decisions row "Where the OAuth block lives"; carried as `decision-to-verify`.

### F3 — `.gitignore` also ignores `__pycache__/`
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Scope Discipline
- **Location**: `.gitignore:2`
- **Detail**: Plan said `dist/` only; `__pycache__/` is a harmless addition (test runs create it under `scripts/`).
- **Fix**: None.
- **Decision**: ACCEPT — trivial and inside the owned file.
