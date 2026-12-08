<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: Point the plugin to the published privacy policy

**Plan**: context/changes/privacy-policy-published-url/plan.md   **Scope**: full plan (increment 1)   **Date**: 2026-12-08
**Round**: 1   **Verdict**: APPROVED   **Findings**: 1

## Verdicts
| Dimension | Verdict |
|---|---|
| Plan Adherence | PASS |
| Scope Discipline | PASS |
| Safety & Quality | PASS |
| Architecture | PASS |
| Pattern Consistency | PASS |
| Success Criteria | PASS |

## Gate 2 re-check (fast path, rs-core §4)
Diff `3e8de2b...HEAD`: 4 files outside `context/` (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md`, `USAGE.md`), one phase, no migration, schema, contract, dependency or security-boundary change, no new module. Gate 2 holds. Diff is metadata and prose only, so no evidence subagents were used. `.claude-plugin/marketplace.json` carries no version or URL, so nothing was missed there.

## Success criteria run locally
- 1.1 manifest assert (privacyPolicyUrl, versions 0.8.3 in both): PASS (exit 0)
- 1.2 README link present, no `rocksoft.pl/privacy` left outside `context/`: PASS (exit 0)
- 1.3 `0.8.3` in README and USAGE, no `0.8.2` left: PASS (exit 0)
- 1.4 `claude plugin validate --profile directory --strict .`: PASS for the criterion as written. The only finding is the known `ICON_MISSING`; no `PRIVACY_URL_MISSING`. (The command itself exits non-zero under `--strict` because of that known warning, which the plan accepts.)
- 1.5 Manual (README link opens the policy): `https://rocksoft.pl/koda/privacy-policy/` returns HTTP 200 from this environment; stays pending for a human look on the preview.

## Findings
### F1 — Codex manifest has no privacy URL
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Scope Discipline
- **Location**: `.codex-plugin/plugin.json`
- **Detail**: Only the Claude manifest carries `privacyPolicyUrl`; the Codex manifest only gets the version bump. This is declared out of scope in the plan Overview ("a Codex `privacyPolicyURL`").
- **Fix**: none in this increment.
- **Decision**: ACCEPT — recorded out-of-scope in the plan Overview.
