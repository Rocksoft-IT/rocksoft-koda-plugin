# Fix round 1 (increment 1, feedback cycle 1)

Report: reviews/impl-review-inc-1-feedback-1.md. Findings fixed: F1. F2 and F3 are ACCEPT, untouched.

## F1: version bump 0.7.0 -> 0.8.0
Edited `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:119`, `USAGE.md:196`.

Adaptation against plan row 1.2: the plan names `0.7.0`, which main took for koda-post-issue-flows; the increment now ships `0.8.0` (minor bump, new capability). plan.md left as is (frozen outside Progress); row 1.2 is read as "both manifests, README and USAGE say the same version", now `0.8.0`.

## Verification (documentation/JSON only, no test suite, no build)
- Phase 1 criteria:
  - 1.1 `python3 -c "import json; json.load(open(f))"` for `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`: all four printed `ok`.
  - 1.2 `grep -n '"version"' .claude-plugin/plugin.json .codex-plugin/plugin.json` -> both `"version": "0.8.0"`; `grep -n '0\.8\.0' README.md USAGE.md` -> `README.md:119`, `USAGE.md:196`; `grep -rn '0\.7\.0' . --exclude-dir=.git --exclude-dir=context` -> no output.
  - 1.3 `dependencies` still present in `.claude-plugin/plugin.json:15` (marketplace files untouched by this fix).
  - 1.5 `git diff --quiet origin/main...HEAD -- skills .mcp.json docs/flow-contract.md` -> exit 0 (`preserved`).
- Phase 2 criteria: `docs/client-setup.md` exists; README links it (2 matches); neither file touched by this fix.
- Red-first proof: not applicable (no tests changed; documentation/JSON fix).
- Full suite and baseline: none exist in this repo for this increment. Build: none.

---

# Fix round 1 (increment 2, feedback cycle 1, PR #16)

Report: reviews/impl-review-inc-2-feedback-1.md. Findings fixed: F1-F7. F8 is ACCEPT, untouched.

## Adaptation (F8, guard `adaptation`)
Distribution (rs-skills dependency, marketplace entries, pinned `rs-skills--v3.2.0` tag; plan phases 1-2 and the "Release pin" paragraph) is withdrawn per the PR #16 feedback; increment 1 is not merged (PR #15 closed). plan.md is frozen outside Progress and was not edited; Progress rows 1.3, 1.4, 2.1 stay as the historical record. Increment 2 no longer depends on increment 1's content. The pending 3.2.0 pin `decision-to-verify` guard no longer applies.

## Changes
- F1: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `.codex-plugin/plugin.json` restored from `origin/main` (no `dependencies`, no `rs-skills` entry, original `keywords`/`capabilities` formatting).
- F6: version 0.10.0 in both plugin.json, `README.md:145`, `USAGE.md:224` (Auto: hook-and-behaviour feature is a minor bump above main's 0.9.0).
- F2: `docs/client-setup.md` retitled "Client setup: Koda in a repository"; dependency sentence, Codex rs-skills config block, `codex plugin add rs-skills@...` and "Pinned release" removed; intro points at the rs-skills bundle.
- F3: `docs/agents-md-section.md` heading "Rocksoft Koda", intro on the managed block, review/plan/implement/archive row and "Use the Rocksoft skills" removed, install Koda-only, example `minKodaVersion` 0.10.0.
- F7: `README.md` lines 29 and 113 reworded, `hooks/` tree reordered. `USAGE.md` has no rs-skills promise, unchanged apart from the version.
- F4: `hooks/scripts/koda_hook.py` says the `rs-orchestrator` agent (the map mentions `rs-skills:rs-orchestrator` only as the plugin alternative); missing-skills note now names the bundle and koda@rocksoft.pl, no `client-setup.md`; `OWN_PLUGINS` kept. Three test assertions updated.
- F5: new `BundleTests` (4 tests; (a), (b), (c) run for both `.claude/skills` and `.agents/skills`, (d) empty fixture).
- Side fix: `UpgradeReminderTests.test_numeric_comparison_not_lexical` used `minKodaVersion` 0.10.0 against the shipped version, which is now 0.10.0; it now runs a script copy under a temporary plugin root saying 0.8.0, so it no longer moves with the version.

## Verification
- `python3 -m unittest discover -s hooks/tests`: `Ran 61 tests ... OK` (baseline before the fix: 57 OK per the review; +4 BundleTests). Full-suite baseline comparison: no new failures.
- `claude plugin test .`: `12 pass, 0 fail`. `claude plugin validate .`: `Validation passed`.
- All five manifest/marketplace/hooks JSON files parse; `grep -c rs-skills` is 0 in `.claude-plugin/*.json` and `.agents/plugins/marketplace.json`; `git diff origin/main --stat -- .claude-plugin .codex-plugin .agents` shows only the two `version` lines.
- Red-first, F5: with `rs_items` temporarily ignoring `repo`-sourced items (`and i["source"] != "repo"`), `-k BundleTests` gives `FAILED (failures=4)` (`test_bundle_skills_count_as_installed_rs_skills` and `test_bundle_skill_overlap_is_reported_and_asked_once`, both locations); restored, 61 OK.
- Red-first, F4: with the pre-fix `koda_hook.py`, `FAILED (failures=4)`: `test_empty_fixture_still_shows_the_missing_note`, `test_local_mode_routes_to_the_orchestrator`, `test_unset_mode_asks_once_with_the_record_command`, `test_map_without_open_changes`; restored, 61 OK.
- Build: none in this repo. `git status --porcelain` after the run lists only the staged paths of this fix.
