<!-- IMPL-REVIEW-REPORT -->
# Implementation Review: Koda skill routing — Increment 2, feedback cycle 1

**Plan**: context/changes/koda-skill-routing/plan.md   **Scope**: increment 2 (phases 3-6), client feedback (PR #16)   **Date**: 2026-12-08
**Round**: 2   **Verdict**: APPROVED   **Findings**: 8

Feedback (`reviews/feedback-inc-2-1.md`, maintainer piotrczyz): the issue is narrowed to what the rs-skills bundle (`build_bundle.py` and its update PRs to subscribers) does not cover. Koda drops its dependency on rs-skills; part 1 (PR #15) is closed unmerged, so nothing of increment 1 may stay needed. Hooks, the local/server question, Koda doctor, the partner message and the Codex update reminder stay. The AGENTS.md section complements the bundle's managed block, and routing and doctor treat bundle skills as installed rs-skills. Version goes above main's 0.9.0.

Jev hint `feedback_out_of_scope=unavailable` (dry); every item is a maintainer instruction inside the issue as narrowed, so all are in scope. No documentation-only shortcut applies: the diff holds code (`koda_hook.py`, tests), but it is one script plus its tests, read directly (no evidence subagents). Base: `origin/main` (PR #16 targets `main`; with #15 closed the branch is no longer stacked, and the diff against `main` now carries increment 1's distribution files). Main 0.9.0 is merged (`f3b3f8e`); `hooks/hooks.json` correctly holds both `modules: ["./register.tsx"]` and the Koda hooks.

Severity note: the then-approved implementation matched the plan; the dependency is a requirement withdrawn after approval. Findings are WARNING (not CRITICAL) because nothing is broken, only unwanted.

## Verdicts
| Dimension | Verdict |
|---|---|
| Plan Adherence | PASS (distribution phases withdrawn per maintainer; adaptation recorded in fix-r1.md) |
| Scope Discipline | PASS (manifests differ from `main` only by the version line) |
| Safety & Quality | PASS |
| Architecture | PASS (no `context/architecture/model.c4`, gate not applicable) |
| Pattern Consistency | PASS |
| Success Criteria | PASS (nothing SKIPPED; Manual rows pending) |

## Success criteria (run locally)
| Check | Result |
|---|---|
| `python3 -m unittest discover -s hooks/tests` | PASS (57 tests OK, 9.0 s) |
| `claude plugin test .` | PASS (12 pass, 0 fail) |
| `claude plugin validate .` | PASS |
| Five manifests/hooks JSON parse; no conflict markers after the merge; `git status --porcelain` empty | PASS |

## Behaviour probe (bundle detection)
Fixture repo with `.claude/skills/rs-plan`, `.claude/skills/rs-impl_review`, `.agents/skills/rs-archive`, `.claude/agents/rs-orchestrator.md` and a repo command `.claude/commands/preflight.md` ("pre-flight code review"), empty `HOME`, no plugin cache. Session start and a "please review the code" prompt: the catalog already counts the bundle skills as rs-skills (`koda_hook.py:274-278`, `is_ours` at `:268`), no "no rs-* skills detected" note, the doctor reports `preflight` vs `rs-impl_review` and the prompt hook asks the single question. So the detection logic is right; what is missing is a test that pins it (F5) and hook text that fits a bundle install (F4).

## Findings
### F1 — Koda still depends on rs-skills and lists it in both marketplaces
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Scope Discipline
- **Location**: `.claude-plugin/plugin.json:11-13`; `.claude-plugin/marketplace.json:13-22` (entry `rs-skills`, `git-subdir`, ref `rs-skills--v3.2.0`); `.agents/plugins/marketplace.json:19-30`
- **Detail**: Maintainer: "Usuń zależność Kody od pluginu rs-skills (dependencies w plugin.json i wpisy rs-skills w obu marketplace'ach)". The bundle installs rs-skills into client repositories, so a second install path through Koda is a duplicate and pins a release tag (3.2.0) that is not published.
- **Fix**: Delete the `dependencies` array from `.claude-plugin/plugin.json`; delete the `rs-skills` entry from `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` so both match `origin/main` apart from the version bump (F6). Keep JSON valid (`claude plugin validate .`).
- **Decision**: FIXED (6d9da16) — verified r2; explicit maintainer instruction.

### F2 — `docs/client-setup.md` is built around installing rs-skills through Koda
- **Severity**: WARNING
- **Impact**: MEDIUM
- **Dimension**: Plan Adherence
- **Location**: `docs/client-setup.md:1-6` (title, "Koda lists rs-skills in its own marketplace"), `:34-35` (dependency sentence), `:55-77` (Codex "both packages", `[plugins."rs-skills@rocksoft-koda"]`, `codex plugin add rs-skills@rocksoft-koda`), `:99-103` ("Pinned release")
- **Detail**: Each of these states something that is no longer true once F1 is applied. The doc itself stays useful (the committed `.claude/settings.json` and `.codex/config.toml` for Koda, per-developer install, hook trust, updates).
- **Fix**: Retitle to "Client setup: Koda in a repository"; say in the intro that the rs-* skills come from the rs-skills bundle (`.claude/skills`, `.agents/skills`), which Rocksoft keeps updated through its own update PRs, and that this guide covers Koda only. Remove the dependency sentence, the Codex rs-skills config block and `codex plugin add rs-skills@…`, and the whole "Pinned release" section (fix the Codex intro "both packages are listed … both are enabled"). Keep hook trust and update sections.
- **Decision**: FIXED (6d9da16) — verified r2; wording the maintainer asked to clean ("docs/client-setup wording that depends on it").

### F3 — AGENTS.md section duplicates the bundle's managed block instead of complementing it
- **Severity**: WARNING
- **Impact**: MEDIUM
- **Dimension**: Plan Adherence
- **Location**: `docs/agents-md-section.md:13-17` (heading "Rocksoft Koda and rs-skills", "Koda brings the Rocksoft rs-* skills with it"), `:41-47` (Workflow table: review/plan/implement/archive rows), `:49-58` ("One-time install" of both hosts), `:90-94` ("Use the Rocksoft skills"), `:66` (example `minKodaVersion`)
- **Detail**: Maintainer: the section must complement the managed block `<!-- rs-skills:begin --> … <!-- rs-skills:end -->` of the bundle, not repeat it. The block already tells the agent how to use the rs-* skills; the section repeats the skill-usage guidance and claims Koda installs them.
- **Fix**: Rewrite so the section only covers what the bundle block does not: routing hooks (session-start map and next step, prompt hint), the one-time local/server question and `.rocksoft/koda.json`, Koda doctor (one notice, one question), Rocksoft as a partner (koda@rocksoft.pl), Codex hook trust and the update reminder, and the `CLAUDE.md` pointer. Rename the heading to "Rocksoft Koda"; open with one sentence that the rs-* skills and their usage are described by the rs-skills managed block, that the section sits outside the `rs-skills:begin/end` markers, and that neither is to be edited inside the other. Drop the "Use the Rocksoft skills" paragraph and the review/plan/implement/archive row (keep "a change" and "a question" rows, which are Koda's routing); make "One-time install" Koda-only and link `client-setup.md`. Update the example `minKodaVersion` to the new version (F6).
- **Decision**: FIXED (6d9da16) — verified r2; explicit maintainer instruction.

### F4 — Hook text names the plugin-namespaced agent and points at the removed plugin install
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Safety & Quality
- **Location**: `hooks/scripts/koda_hook.py:458`, `:625`, `:630` (`rs-skills:rs-orchestrator`), `:478-479` ("if rs-skills is not enabled, see docs/client-setup.md"), `:28` (`OWN_PLUGINS`), `:645` ("from rs-skills")
- **Detail**: With the bundle, the agent is installed as `rs-orchestrator` in the repo, not as `rs-skills:rs-orchestrator` (that namespace exists only for a plugin install), so the local-mode instruction would point the model at a name that does not resolve. The missing-skills note sends the developer to a Koda guide that no longer installs rs-skills.
- **Fix**: Say "the `rs-orchestrator` agent" in all three places (mention `rs-skills:rs-orchestrator` only as the alternative when rs-skills is installed as a plugin). Reword the note to: no rs-* skills detected; the repository needs the rs-skills bundle (`.claude/skills`, `.agents/skills`), ask the user to contact Rocksoft (koda@rocksoft.pl); drop the `client-setup.md` pointer. Keep `OWN_PLUGINS` as is (a plugin-installed rs-skills still counts as ours). Update the three test assertions that expect `rs-skills:rs-orchestrator` (`hooks/tests/test_koda_hook.py:105`, `:482`, `:497`).
- **Decision**: FIXED (6d9da16) — verified r2; required by "traktować skille z bundla jako zainstalowane rs-skills".

### F5 — No test pins that bundle skills count as installed rs-skills
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Success Criteria
- **Location**: `hooks/tests/test_koda_hook.py` (`DoctorTests.add_rs_skill` at `:265-270` only writes into the plugin cache `~/.claude/plugins/cache/*/rs-skills/*`)
- **Detail**: Every doctor and note test installs rs-skills the plugin way, so the bundle path, the maintainer's requirement, is untested; a later change to `build_catalog` could break it silently. Behaviour is correct today (probe above).
- **Fix**: Add tests with no plugin cache and rs-* skills only under `<repo>/.claude/skills/` and, separately, `<repo>/.agents/skills/`: (a) session start has no "no rs-* skills were detected" note; (b) with the same fixture plus a repo command overlapping a bundle skill (e.g. `preflight` and `rs-impl_review`), session start shows the doctor notice and the prompt hook offers the one question; (c) a bundle skill is never reported as the repo side of an overlap; (d) an empty fixture (no plugin cache, no bundle) still shows the note. Record in `fix-r1.md` that the new tests fail when `rs_items` ignores `repo`-sourced items, or state that this was checked by temporarily editing it.
- **Decision**: FIXED (6d9da16) — verified r2; pins the requested behaviour.

### F6 — Version equals main's 0.9.0
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Plan Adherence
- **Location**: `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:145`, `USAGE.md:224`
- **Detail**: Main is at 0.9.0 and this branch changes shipped behaviour (new hooks), so the version must be higher or installed copies never update. A hook-and-behaviour feature is a minor bump; the repo's minor series is open-ended (the test at `test_koda_hook.py:259` already covers 0.10.0 vs 0.8.0 numerically).
- **Fix**: Set `0.10.0` in all four places (Auto; one-line reason in `fix-r1.md`). Keep `.codex-plugin/plugin.json` in main's original formatting (this branch rewrote the `keywords` and `capabilities` arrays one item per line, lines 9-15 and 24-27: pure noise against `main`); only the `version` line should differ.
- **Decision**: FIXED (6d9da16) — verified r2; explicit maintainer instruction.

### F7 — README still says Koda comes with rs-skills
- **Severity**: WARNING
- **Impact**: LOW
- **Dimension**: Scope Discipline
- **Location**: `README.md:29` ("Claude Code i Codex, razem z rs-skills"), `:113` (`client-setup.md        # konfiguracja zespołu: Koda + rs-skills`), and the file tree at `:114-120` where `register.tsx` is listed after `scripts/` and `tests/` under `hooks/` with a `│   ├──` connector (misordered entry, should be `register.tsx` first and `tests/` last with `└──`)
- **Detail**: Both lines promise what F1 removes. Not covered by F2 since it is a different file.
- **Fix**: Line 29: "Konfigurację zespołu w repozytorium klienta (Claude Code i Codex) opisuje docs/client-setup.md; skille rs-* dostarcza bundle rs-skills, który Rocksoft aktualizuje w repozytorium klienta własnymi PR-ami." Line 113 comment: "konfiguracja zespołu: Koda". Also reorder the tree under `hooks/`: `hooks.json`, `register.tsx`, `scripts/koda_hook.py`, then `tests/` as the last entry with `└──`. Check `USAGE.md` ("Routing w Claude Code i Codex") for the same promise; it has none today, change only if the fix introduces one.
- **Decision**: FIXED (6d9da16) — verified r2; consequence of the requested removal.

### F8 — Plan and review artifacts still describe the distribution part
- **Severity**: OBSERVATION
- **Impact**: LOW
- **Dimension**: Plan Adherence
- **Location**: `context/changes/koda-skill-routing/plan.md` (increment 1, phases 1-2, "Release pin" paragraph, "Depends on 1" for increment 2), `reviews/impl-review-inc-1*.md`, `reviews/feedback-inc-1-1.md`
- **Detail**: The plan is a historical record of what was built and approved; the maintainer's scope change supersedes phases 1-2, and increment 2 no longer depends on increment 1's content. Rewriting history is not worthwhile, and `plan.md` is outside the implementer's fix scope once implementing.
- **Fix**: none in code. `reviews/fix-r1.md` records the adaptation: distribution (rs-skills dependency, marketplace entries, pinned tag) withdrawn per PR #16 feedback; increment 1 not merged.
- **Decision**: ACCEPT — recorded as an `adaptation` guard; the pending 3.2.0 pin guard from the earlier summary no longer applies.

## Round 2 (re-review of fix 6d9da16, record af1a7f6)
Read `fix-r1.md` and the fix diff. F1: `.claude-plugin/plugin.json`, both marketplaces and `.codex-plugin/plugin.json` equal `origin/main` except `version` (0.10.0); no `rs-skills` string left in `.claude-plugin`, `.agents`, `.codex-plugin`. F2/F3/F7: client-setup and AGENTS section read correctly without the dependency (managed-block intro, no skill-usage duplication, Koda-only install), README lines and `hooks/` tree fixed. F4: hook text says the `rs-orchestrator` agent, missing note names the bundle and koda@rocksoft.pl; three assertions updated and now also assert absence of the namespaced name. F5: `BundleTests` (a-d) cover `.claude/skills` and `.agents/skills`, with red-first proof recorded. F6: 0.10.0 in manifests, README, USAGE, AGENTS example. Re-run: `python3 -m unittest discover -s hooks/tests` 61 OK; `claude plugin test .` 12 pass; `claude plugin validate .` passed; `git status --porcelain` empty. No ACCEPT finding touched; the fix stayed inside owned files (plus the side fix to the numeric-version test, which no longer moves with the shipped version). Verdict APPROVED; last increment.

## Round 1 notes
Re-review after `rs-implement … --from-review` is scoped to F1-F7: manifests and marketplaces carry no `rs-skills`, `docs/client-setup.md` and `docs/agents-md-section.md` read correctly without the dependency, the new bundle tests exist and pass, full unittest suite and `claude plugin test .` / `validate .` pass, version is 0.10.0 everywhere. The kept features (routing hooks, mode question and `.rocksoft/koda.json`, Koda doctor, partner message, Codex update reminder) must stay untouched apart from F4's wording.
