<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: Koda skill routing — Increment 1, feedback cycle 1

**Plan**: context/changes/koda-skill-routing/plan.md   **Scope**: increment 1 (phases 1-2), client feedback   **Date**: 2026-11-30
**Round**: 3   **Verdict**: APPROVED   **Findings**: 4

Feedback (PR #15, piotrczyz): "version 0.7.0 [is] already merged into the main branch. Can you check if we should bump the version?" Jev hint `feedback_out_of_scope=no`: treated as in scope. Documentation/JSON-only diff, reviewed inline. Base: `origin/main` (c82e032).

## Verdicts
| Dimension | Verdict |
|---|---|
| Plan Adherence | PASS (plan's `0.7.0` superseded by main; adaptation recorded in fix-r1.md) |
| Scope Discipline | PASS |
| Safety & Quality | PASS |
| Architecture | PASS (no `context/architecture/model.c4`) |
| Pattern Consistency | PASS (minor bump per new capability, precedent 0.5.0 -> 0.6.0 codex-support, 0.6.0 -> 0.7.0 post-issue-flows) |
| Success Criteria | PASS |

## Evidence
- `origin/main:.claude-plugin/plugin.json:3` is `0.7.0`; it arrived with `6980e8a feat(koda-post-issue-flows): wiring and version bump (p5)`, a different change.
- Branch after the clean merge of main: `git diff origin/main...HEAD` on both manifests, README.md and USAGE.md carries no version line. This increment changes the manifests (adds `dependencies: ["rs-skills"]`) and both marketplaces (adds rs-skills) with the version unchanged at `0.7.0`.
- plan-brief Key decisions "Version": new capability = minor bump; Claude auto-update is version-keyed. A user who already installed 0.7.0 (post-issue-flows) sees an identical version after this increment merges, so neither auto-update nor a Codex `marketplace upgrade` has a reason to fetch the new manifest. The dependency on rs-skills would reach new installs only.
- Re-run: four JSON files parse (PASS); `git diff --quiet origin/main...HEAD -- skills .mcp.json docs/flow-contract.md` (PASS).

## Findings
### F1 — Version is not bumped by this increment; installed 0.7.0 copies would not receive the rs-skills dependency
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Safety & Quality
- **Location**: .claude-plugin/plugin.json:3, .codex-plugin/plugin.json:3, README.md:119, USAGE.md:196
- **Detail**: The client is right. The plan's bump (`0.6.0` -> `0.7.0`) was made obsolete when main took `0.7.0` for koda-post-issue-flows. This increment adds a feature (rs-skills dependency + marketplaces), so a minor bump is due: `0.7.0` -> `0.8.0`. Increment 2 (hooks, routing) ships in the same release train and needs no second bump of its own as long as it merges after this one; `0.8.0` is the version the setup guide's hooks text refers to.
- **Fix**: Set `version` to `0.8.0` in both plugin manifests (equal values, FR constraint), `README.md` `## Wersja` (line 119) and the last line of `USAGE.md` (line 196, "w wersji `0.8.0`"). Nothing else in this increment's tree names the version outside `context/` (checked: `docs/client-setup.md`, marketplaces, `skills/` carry none; `skills/rs-feature/references/issue-template.md:136` `rs-feature 0.2.0` is the skill's own version, unrelated).
- **Decision**: FIXED (e99bceb) — verified r2

### F2 — `context/` text of this change names 0.7.0 as the target
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Plan Adherence
- **Location**: plan.md:92,170,180,189,193,198,457; plan-brief.md:19,52,73; reviews/impl-review-inc-1.md:23
- **Detail**: These record what was planned and reviewed at the time (and `0.6.0` as the pre-state in change.md). plan.md is frozen once implementing (rs-core §7), and the earlier review is a dated record.
- **Fix**: none; the fix report (`reviews/fix-r1.md`) records the bump to `0.8.0` as an adaptation against plan row 1.2.
- **Decision**: ACCEPT — historical records; the plan's `0.7.0` was a point-in-time value, superseded by main.

### F3 — Increment 2 (stacked on this one) names the version in code, tests and docs
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Scope Discipline
- **Location**: branch `feat/koda-skill-routing/2` (see list below)
- **Detail**: After the bump is merged into increment 2 (base first, rs-core §6), these stay at 0.7.0 unless changed there. Everything below was checked at `origin/feat/koda-skill-routing/2`:
  1. `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:123`, `USAGE.md:176`: come in through the merge of this increment; the merge will conflict or silently keep `0.7.0` only if increment 2 touched those lines. It did touch README.md and USAGE.md (different hunks), so check the merged result still says `0.8.0`.
  2. `docs/agents-md-section.md:66`: example `.koda/koda.json` with `"minKodaVersion": "0.7.0"`. Change to `0.8.0` (the first version with hooks; on Codex a session older than that is told to upgrade, so 0.7.0 would never trigger the reminder for installs that predate the hooks).
  3. `hooks/tests/test_koda_hook.py:259`: comment "0.10.0 is newer than 0.7.0 ..." becomes stale; reword to 0.8.0. The assertion itself is version-independent (`own_version()` reads the manifest at lines 21-22, 244-245), as is `hooks/scripts/koda_hook.py` (reads the manifest; no literal version).
  4. `hooks/hooks.json`, `hooks/scripts/koda_hook.py`, `docs/client-setup.md`, `context/foundation/tech-stack.md:41`: no literal version (checked). `docs/client-setup.md:103` says the pin is bumped together with the Koda plugin version, no number.
  5. `context/archive/2026-11-23-koda-skill-routing/*` and `context/changes/koda-skill-routing/reviews/pr-summary.md` on that branch: historical, leave. Any increment-2 summary or review text that states "0.7.0" as the release should say `0.8.0`.
  Test run for increment 2 after the change: `python3 -m unittest` in `hooks/tests` (or its documented command); expected unchanged.
- **Fix**: for the caller: propagate in increment 2 as items 1-3.
- **Decision**: ACCEPT — outside this increment's scope; recorded so the orchestrator can propagate.

## Round 2
Re-review of fix e99bceb (read `reviews/fix-r1.md` and the commit diff). The diff touches exactly the four files named in F1 (both manifests `0.8.0`, README.md:119, USAGE.md:196) plus `fix-r1.md`; no ACCEPT finding touched. Re-run: four JSON files parse (PASS); both manifests `0.8.0` and equal (PASS); `grep 0.7.0` outside `context/` returns nothing (PASS); `git diff --quiet origin/main...HEAD -- skills .mcp.json docs/flow-contract.md` (PASS). No suite or build exists. F2 and F3 stay ACCEPT; F3's list is for propagation into increment 2. Criterion 1.2 is read as "manifests, README and USAGE agree", now `0.8.0`.
`next: rs-archive` is not due: increment 2 is still pending.

### F4 — Merge of main (0944ee0) resolved the version to main's 0.8.3, which undoes the F1 bump
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Safety & Quality
- **Location**: .claude-plugin/plugin.json:3, .codex-plugin/plugin.json:3, README.md:131, USAGE.md:196
- **Detail**: Before the merge the branch carried `0.8.0` (F1, e99bceb). Main moved on to `0.8.3` (`336d83f`), and the four conflicts were resolved by taking main's version in all four files. Everything else was kept correctly: `dependencies: ["rs-skills"]` in the Claude manifest, `privacyPolicyUrl` and `license` from main, both marketplace entries for rs-skills (pin `rs-skills--v3.2.0`), the README link to `docs/client-setup.md` next to main's privacy and LICENSE lines, no conflict markers, four JSON files parse. But the diff of this increment against main now carries no version line at all (`git diff 336d83f HEAD` on the manifests shows only the dependency and formatting). That is exactly the F1 state again: an install already at `0.8.3` sees an identical version after this merges, so Claude's version-keyed auto-update and Codex `marketplace upgrade` have no reason to fetch the manifest with the rs-skills dependency. The merge also made `0.8.0` (named in F3 for increment 2: `minKodaVersion` example, test comment, "first version with hooks") lower than what main already released.
- **Fix**: Bump to the next minor, `0.9.0` (new capability, as in F1), in both manifests (equal values), `README.md` `## Wersja` (line 131) and the last line of `USAGE.md` (line 196, "w wersji `0.9.0`"). Nothing else outside `context/` names the version. F3 items 2-3 and the `pr-summary.md` wording then read `0.9.0` instead of `0.8.0`.
- **Decision**: FIXED (980f895) — verified r3

## Merge re-check (0944ee0)
Repair round after merging main. Checked: both manifests parse and are equal (`0.8.3`), Claude manifest keeps `dependencies: ["rs-skills"]`, `privacyPolicyUrl` and Codex/Claude `license` come from main, marketplaces unchanged from the approved state, README keeps the `docs/client-setup.md` link and main's privacy/LICENSE text, USAGE differs from main by nothing, no conflict markers. Diff against main is limited to this increment's own files. No suite or build exists. Result: the only defect is F4. This is a new defect created by the merge, not a finding left open after two fix rounds, so it is not counted toward the round-3 rule; rounds stay at 2.

## Round 3
Re-review of fix 980f895 (F4), read `reviews/fix-r2.md` and the commit diff. It touches exactly both manifests (`0.9.0`), `README.md:131`, `USAGE.md:196` and `fix-r2.md`; no ACCEPT finding touched. Re-run: four JSON files parse (PASS); both manifests equal at `0.9.0`, README and USAGE agree, `0.8.3` appears nowhere outside `context/` (PASS); `dependencies: ["rs-skills"]` still in the Claude manifest (PASS). No suite or build exists. F3 note: increment 2 should read `0.9.0` where it names the release (`minKodaVersion` example, test comment). The round counter reflects the review of the merge repair, a new defect, not an unresolved finding after two fix rounds. `next: rs-archive` is not due: increment 2 is still pending.
