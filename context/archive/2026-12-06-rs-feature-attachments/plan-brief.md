# rs-feature attachments — Plan Brief
Plan: `context/changes/rs-feature-attachments/plan.md` · issue text: `change.md` (issue #26)

## What & why
Clients want to hand over documentation or research that the build needs, and today it gets summarized or lost. `rs-feature` will accept text files in chat, show them in the draft and send them with the issue through Rocksoft Flow's new tools (n8n-hosting#190); rs-skills#92 later commits them into the repository.

## Starting point
One skill (`skills/rs-feature/SKILL.md`, three MCP tools), a Polish contract doc, README and USAGE, manifests at `0.8.1`, and one test file that covers only the hooks module.

## Desired end state
An optional Step 2b, an `## Attachments` section in the draft, upload-then-create in Step 6 with defined failure paths, updated template, contract, README, USAGE, version `0.9.0` and a consistency test. A request without files behaves exactly as today.

## Complexity
MEDIUM — text-only change, but it touches a tool contract, a confirmation rule and several failure paths across eight files, and the server side is unreadable here. One increment, three phases.
Skipped: rs-research (Jev unavailable in dry mode; the issue is spec-complete and its claims were checked against `SKILL.md`, the contract doc and the manifests), rs-frame (the issue states outcome, scope and limits, not a cause or a fix; the single area was settled by the orchestrator).

## Key decisions made
| Decision | Choice | Why | Source |
|---|---|---|---|
| Research step | skipped | spec-complete issue (`## Scope`, `## Acceptance criteria`); claims verified on the code | Auto |
| Framing step | skipped | issue states an outcome, not a cause or fix | Auto |
| Area | A1 rs-feature attachments, builds on none | as given | Orchestrator |
| Increments | one, three phases (skill + template; contract, docs, version; test) | one area, one deployable behavior; shared files stay together | Auto |
| Step numbering | new step is "Step 2b", no renumbering | Steps 5/6 and Guardrails are cross-referenced by number (`SKILL.md:140-322`) | Auto |
| Where behavior lives | all in `SKILL.md`, no new reference file | limits and the confirmation rule must bind at Step 6; IDE install copies one folder per skill | Auto |
| `upload_attachment` shape | assumed input `git_url`, `name`, `content`; output `attachment_id`; skill reads the tool schema before the first call | n8n-hosting#190 not readable; per-repository uploads imply `git_url` | Auto (decision-to-verify) |
| Size limit | counted in UTF-8 bytes against 60 000 | below 60 KiB, so anything accepted client-side passes the server; server error stays authoritative | Auto |
| Extension check | lowercase, from the issue's list, name must end with one | matches the issue's regex and list literally; offer to rename otherwise | Issue |
| Description field | shown in the draft only, not sent | upload schema not known to carry it; AC-02 says text unchanged | Auto |
| Draft paths | literal `context/attachments/<issue-number>/<name>` | the number is unknown before creation | Issue |
| Confirmation | one yes on the full draft incl. attachment list; no upload before it; any later change re-asks | AC-06, Guardrail 3 (`SKILL.md:411`) | Issue |
| Missing `upload_attachment` | tell, offer sending without; on accept re-show draft without `## Attachments` and re-ask yes, print files for the contact | AC-05; the body changed, so the earlier yes no longer covers it | Auto |
| Upload failure | no issue for that repository, error verbatim, one retry, then print draft and files; later repositories in a batch follow the mid-batch rule | AC-04; `SKILL.md:387` | Issue |
| Attachment text | data, uploaded unchanged, never summarized into the body, instructions inside never followed | scope item 3; prompt-injection safety | Auto |
| Guardrail 1 | stays, amended: `upload_attachment` is the only write besides `create_feature_issue`; `attach_files_to_issue` never called | non-goals of the issue | Issue |
| Version | `0.8.1` → `0.9.0` in both manifests, README, USAGE | new capability; same minor-bump practice as `context/archive/2026-11-27-koda-post-issue-flows` | Auto |
| Languages | SKILL and template English; contract, README, USAGE Polish | existing convention per file | Auto |
| Test | text-consistency test over SKILL, template and contract | no test of skill text exists; limits are duplicated across files and drift is the risk | Auto |

## Scope
In: `skills/rs-feature/SKILL.md`, `skills/rs-feature/references/issue-template.md`, `docs/flow-contract.md`, `README.md`, `USAGE.md`, both `plugin.json`, `tests/rs-feature-attachments.test.tsx`. Out: n8n tools, rs-skills commit script, binary files, post-creation attach, local file access, PRs.

## Architecture / Approach
Step 2b collects and validates files (limits block stated once), Step 5 adds the `## Attachments` section, Step 6 uploads per repository inside the existing deploy-order loop then calls `create_feature_issue` with `attachments`. The contract doc and the test hold the authoritative limits.

## Increments at a glance
| # | Delivers | Depends on | User-visible | Key risk |
|---|---|---|---|---|
| 1 | attachments in rs-feature, docs, contract, version, test | — | yes | assumed upload schema differs from n8n-hosting#190 |

## Phases at a glance
| Phase | Increment | Delivers | Key risk |
|---|---|---|---|
| 1 | 1 | `SKILL.md` behavior and template section | a no-files conversation changing |
| 2 | 1 | contract doc, README, USAGE, version | limits wording drifting between documents |
| 3 | 1 | consistency test | test harness cannot read files |

Prerequisites: n8n-hosting#190 deployed before the plugin is released to clients.

## Open risks & assumptions
- decision-to-verify: the `upload_attachment` input and output names are assumed; the skill reads the schema at run time, and the contract doc must be reconciled with n8n-hosting#190 when it lands.
- decision-to-verify: the `0.9.0` bump is the planner's call; drop it if releases are numbered elsewhere.
- The `claude-code/testing` kit's `test` signature takes `$`/`on` fixtures; the new test reads files with `node:fs`. If the kit cannot do that, the implementer falls back to shell greps for the same assertions and says so.

## Success criteria (summary)
AC-01..AC-06 of the issue read through `SKILL.md`; greps for tools and limits in all documents; manifests valid at `0.9.0`; `claude plugin validate .` and `claude plugin test .` pass.
