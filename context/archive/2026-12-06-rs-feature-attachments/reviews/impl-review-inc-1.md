<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: rs-feature attachments

**Plan**: context/changes/rs-feature-attachments/plan.md   **Scope**: increment 1 (phases 1-3)   **Date**: 2026-12-06
**Round**: 1   **Verdict**: APPROVED   **Findings**: 2

Reviewed inline (code part of the diff is one 87-line test file; the rest is Markdown/JSON), no evidence subagents. Base: `main`.

## Verdicts
| Dimension | Verdict |
|---|---|
| Plan Adherence | PASS (one recorded adaptation, F1) |
| Scope Discipline | PASS |
| Safety & Quality | PASS |
| Architecture | PASS (no `context/architecture/` model; gate not applicable) |
| Pattern Consistency | PASS |
| Success Criteria | PASS |

## Findings
### F1 — Consistency test is a node:test `.mjs`, not the planned `.tsx` run by `claude plugin test`
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Plan Adherence
- **Location**: `tests/rs-feature-attachments.test.mjs:1-8` (plan Phase 3: `tests/rs-feature-attachments.test.tsx`)
- **Detail**: The plan asked for a `.tsx` test inside the `claude plugin test .` kit. The implementer wrote a plain `node:test` file because that sandbox cannot read files (advisor-backed). Judged on its merits: the adaptation is sound. The test needs to read three Markdown files, and `node:fs` does it with no dependency; `claude plugin test .` still passes (12 pass, 0 fail) and the new file does not disturb it. Cost: nothing runs the new file automatically (no CI in the repo, `tech-stack.md` Commands does not list `node --test`), so the drift guard is only as good as someone running it. Plan rows 3.1 and 3.2 are literally unmet as written (3.2 names a `.tsx` path that does not exist); the intent is met: `grep -c "^test(" tests/rs-feature-attachments.test.mjs` = 7 (>= 4), and the test file passes (7/7).
- **Fix**: Optional follow-up outside this increment: add `node --test tests/*.test.mjs` to `context/foundation/tech-stack.md` Commands.
- **Decision**: ACCEPT — the plan's form could not be built in this environment; behaviour intent preserved. Raised as `adaptation` guard.

### F2 — Two over-long lines in SKILL.md after in-place edits
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Pattern Consistency
- **Location**: `skills/rs-feature/SKILL.md` (tenant-access sentence "denial instead of its normal result. Check for this…" and the "Mid-batch failure" bullet)
- **Detail**: Two edited lines exceed the file's ~80-column wrapping. Cosmetic only; no behaviour effect.
- **Fix**: Rewrap when the file is next touched.
- **Decision**: ACCEPT — cosmetic.

## Plan adherence (file classification)
- In plan and diff: `skills/rs-feature/SKILL.md`, `skills/rs-feature/references/issue-template.md`, `docs/flow-contract.md`, `README.md`, `USAGE.md`, both plugin manifests.
- In diff, not in plan as named: `tests/rs-feature-attachments.test.mjs` (the planned `.tsx`, F1).
- In plan, not in diff: none.

## Behaviour read-through (AC-01..AC-06 against `SKILL.md`)
- AC-01: Step 2b "no" path: no further question or mention; `attachments` "omitted entirely" (Step 6 field list); draft unchanged without files.
- AC-02: Step 6 upload per file in draft order, then `create_feature_issue` with `attachments: [attachment_id…]`; success message lists attached files.
- AC-03: Step 2b limits block (5 files, 60 000 bytes, UTF-8 text, name pattern + extensions, unique names) checked on every list change, tells the client and asks shorten/rename/drop; Step 5 and Step 6 re-run it.
- AC-04: Step 6 "`upload_attachment` fails": verbatim error, no issue for that repository, one retry, then draft and files printed.
- AC-05: Step 6 "not exposed / not found": tell, offer without files, redraft without section, ask yes again, print files; decline prints and stops.
- AC-06: "Nothing is uploaded before the yes" in Step 6 and Guardrail 3; question names the files; any later change re-asks.
- Guardrails 1-8 numbering intact, 9 appended; no step renumbered (8 `### Step [0-6]` headings); `attach_files_to_issue`, `create_spec_pr`, `create_change_pr` only in prohibitions. Template section order untouched, `## Attachments` placed after Constraints. Limits identical in SKILL.md, flow-contract.md, USAGE.md, README.md (checked by reading; Phase 2.6).

## Success criteria
| # | Check | Result |
|---|---|---|
| 1.1 | `grep -c upload_attachment SKILL.md` = 8 (>= 8); `attachments: [` present | PASS |
| 1.2 | `### Step 2b` and template `## Attachments` | PASS |
| 1.3 | every limit string in SKILL.md | PASS |
| 1.4 | `grep -c "^### Step [0-6]"` = 8 | PASS |
| 2.1 | contract names `upload_attachment`, `attachments`, `attach_files_to_issue` | PASS |
| 2.2 | `trzech narzędzi` count 0 | PASS |
| 2.3 | README `upload_attachment`, USAGE `Załączniki` | PASS |
| 2.4 | manifests parse; no `0.8.1` left; `"version": "0.9.0"` once per manifest | PASS |
| 2.5 | `claude plugin validate .` | PASS (with directory-profile warnings only) |
| 3.1 | `claude plugin test .` | PASS (12 pass, 0 fail); new file run separately with `node --test`: 7/7 PASS |
| 3.2 | `^test(` count >= 4 | PASS on the `.mjs` (7); literal `.tsx` path absent (F1) |
| 3.3 (manual) | changing `60 000` to `70 000` in a throwaway copy fails the limits test | verified by reviewer (copy under /tmp, nothing on the branch touched); row stays as recorded in plan |
| 1.5, 2.6 (manual) | read-through and limit comparison | verified from diff evidence above; boxes left for the human |

## Guards
- `adaptation`: test is `.mjs` run with `node --test`, not a `.tsx` in `claude plugin test .` (F1).
- `manual-pending`: 1.5, 2.6, 3.3 unchecked in plan Progress (evidence above).
- `decision-to-verify`: the plan's assumed `upload_attachment` input/output schema (`git_url`, `name`, `content` -> `attachment_id`, `name`, `size`) is unconfirmed against Rocksoft-IT/n8n-hosting#190; the skill reads the real schema before the first call.
