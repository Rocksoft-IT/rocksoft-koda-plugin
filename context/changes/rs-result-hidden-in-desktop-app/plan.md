# Hide the rs-result block in the Claude desktop app too — Implementation Plan

## Overview
`rocksoft-koda` 0.8.0 hides the `json rs-result` block only in a session that starts interactive with a surface, and only for fences labelled `json`. The Claude desktop app starts its session with `isInteractive: false` and no surface, and the model may write the fence as `rs-result` or bare, so the block is still shown. This change removes the session-start gate, widens fence recognition, replaces the two gate tests, fixes the docs wording and releases 0.8.1.

## Current State Analysis
- Gate confirmed: `hooks/register.tsx:67-79` sets `isLocal = e.isInteractive && e.surface !== null` in `session.start`, registers `/rs-result` only when true, and `ui.render` returns early on `!isLocal` (`hooks/register.tsx:92`).
- Fence too narrow, confirmed: `FENCE_OPEN` (`hooks/register.tsx:7`) requires `json`, `jsonc` or `json5` right after the backticks, so a bare or `rs-result` fence is never opened, and its closing fence can then be read as an opening one.
- `looksLikeRsResultSoFar` (`hooks/register.tsx:29-33`) ends with `/^[\s{]*$/.test(body)`, which would hide an empty unclosed bare fence once bare fences become candidates; the issue wants only an empty JSON fence hidden.
- Tests: `tests/register.test.tsx` has 11 tests; the `boot` helper starts the session with `interactive ?? true` and `surface: interactive === false ? null : 'terminal'` (`:7-18`), and the two gate tests are at `:88-98`. The helper cannot yet start a session without a surface and attach one afterwards.
- `claude plugin test .` runs here (11 pass, claude 2.1.333) and `claude plugin validate .` passes with warnings, so Phases 1 and 2 are checkable by command.
- Version `0.8.0` appears in `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:124` and `USAGE.md:196`.
- Wording to fix: `README.md:10` ("tylko Claude Code", "w lokalnej, interaktywnej sesji") and `context/foundation/tech-stack.md:13` ("in local sessions"). `USAGE.md` has no module wording, only the version line. `README.md:102` and the `tests/` tree entry stay accurate.
- Not verifiable on this machine: the real desktop app, a real `claude -p` run with the plugin installed (AC-05), marketplace install (AC-06).

## Desired End State
In a session that starts with no surface and `isInteractive: false` and gets a surface later, a skill reply ending with the block shows the text and `Status: ...` without the block, on terminal, desktop, vscode and mobile, whichever of `json rs-result`, `json`, `rs-result` or a bare fence the model wrote. Other code blocks are untouched, `blocked` or open-`questions` blocks stay visible, `/rs-result` exists at every session start and toggles. `-p`/SDK output is unchanged because nothing renders there. Docs say the module works wherever a surface draws, and both manifests read 0.8.1.

### Key discoveries
- No render-time gate is needed: `ui.render` fires only where a surface draws, so server runs never reach the handler (issue, cause 1).
- The isShown atom key stays `{ plugin: 'rocksoft-koda', key: 'isShown' }` (`hooks/register.tsx:4`) and `types/index.d.ts` already declares it; neither changes.
- `hooks/hooks.json`, `.mcp.json`, `skills/` and `docs/flow-contract.md` stay untouched (issue constraints).

## What we're NOT doing
- Changing the rs-skills contract, its Stop hook or the repository bundle tooling.
- Hiding anything other than the `rs-result` block.
- Codex support for the module.
- Any change to what the model, Cezar or a `-p`/SDK run receives or prints.
- Changing `types/index.d.ts` or `hooks/hooks.json`.

## Implementation Approach
Use the issue's reference implementation as the basis for `hooks/register.tsx`: a generic fence opener capturing language and info string, a `CANDIDATE_LANG` filter (none, `json`, `jsonc`, `json5`, `rs-result`), every non-candidate fence kept whole and skipped, `looksLikeRsResultSoFar` restricted to JSON-language fences for the empty-body case, and no `isLocal` state. Adapt to the file's existing style (the issue's version drops the `export` on `clean`; keep the current export if nothing breaks, it is harmless). Alternative considered and rejected: keep a gate but widen it to `isInteractive || surface`; it would still depend on unverified session values from the desktop app, while a per-render decision needs none.

Tests: change `boot` so a session can start the way the desktop app starts (no surface, `isInteractive: false`) and then attach a surface, and add the three tests the issue describes in place of the two gate tests; keep the other nine. How the stand-in terminal attaches a surface depends on the `claude-code/testing` kit; the implementer adapts to its real API.

Single increment: the issue is one area, the fix, docs and bump are one small deployable unit, and a user-visible PR waits for a human, who runs the release checks (AC-05, AC-06) that no autonomous run can.

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Hide the block on every surface, docs, release 0.8.1 | 1-2 | — | yes | in-progress | — |

## Critical Implementation Details
- **Streaming.** Unclosed fence rules after the change: named `rs-result`, or already showing `"skill"` or `"status"`, or an unclosed JSON-language fence still empty (only whitespace or `{`) is hidden; an unclosed bare fence is shown, even when empty.
- **Skip other languages whole.** A `python` fence, even one containing `{"skill": "rs-x", "status": "ok"}`, is kept and its closing fence skipped, so it cannot be read as an opener of the next block.
- **Fail open.** Any non-match returns `next(e)` unchanged; the stored message (Ctrl+O) and model input are never touched.
- **Release gate.** AC-05 and AC-06 stay Manual rows: the PR is user-visible, so it waits for a human to run them before merging.

## Phase 1: Module without the gate, wider fences, tests
### Overview
Fix both defects in `hooks/register.tsx` and replace the two gate tests with the three new ones.

### Required changes
#### 1. Hooks module
- **File**: `hooks/register.tsx`
- **Goal**: Remove the `isLocal` gate so `session.start` always registers `/rs-result` and `ui.render` decides per render; recognize fences with no language, `json`, `jsonc`, `json5` or `rs-result`, with or without extra words; keep other-language fences whole; keep hiding by content and keep `blocked`/non-empty `questions` visible; apply the streaming rules in Critical Implementation Details.
- **Contract**: `export const register: Register`; handlers `session.start` (registers `/rs-result`, then `next(e)`), `command.run` (`rs-result`, unchanged output texts: `shown` / `hidden ... ctrl+o`), `ui.render` on `AssistantMessage` (skips `isSummary` and shown mode, otherwise rewrites `props.text` through `clean`); no reads of `e.isInteractive` or `e.surface`.

#### 2. Tests
- **File**: `tests/register.test.tsx`
- **Goal**: Start sessions as the desktop app does and cover the new behaviour: (1) the block is hidden on all four surfaces (terminal, desktop, vscode, mobile) when written as `json rs-result` after a line of reply text and before `Status: ready`, leaving `Podsumowanie:` and `Status: ready`; (2) the issue's fixture (the failing reply's block with `"questions":[]`) is hidden under `json rs-result`, `json`, `rs-result` and a bare fence; (3) a `python` block, a bare block of ordinary code and a `python` block holding `{"skill": "rs-x", "status": "ok"}` stay as written with an rs-result block after the bare one removed, and an unclosed bare fence stays visible while streaming. Remove the tests "leaves every block untouched in a -p / SDK session" and "hides nothing in a session that never started"; keep the other nine.
- **Contract**: 12 tests in total; the `boot` helper can start a session without a surface and attach one afterwards.

### Success criteria
#### Automated
- `claude plugin test .` passes with 12 tests and 0 failures
- `claude plugin validate .` passes
- `! grep -qE 'isLocal|isInteractive|surface' hooks/register.tsx`
- `! grep -q 'never started' tests/register.test.tsx && ! grep -q 'SDK session' tests/register.test.tsx`
- The three new tests fail against the 0.8.0 module: with `hooks/register.tsx` temporarily replaced by `git show main:hooks/register.tsx`, `claude plugin test .` reports failures in the new tests; restore the fix afterwards and re-run green
- `git diff --quiet main -- hooks/hooks.json types .mcp.json skills docs/flow-contract.md`
#### Manual
- In a session started like the desktop app (no surface first, a surface after), a skill reply ending with `json rs-result`, `json`, `rs-result` or a bare fence shows the text and `Status:` without the block, and `/rs-result` appears in the slash menu and toggles (AC-01, AC-03)

## Phase 2: Docs wording and release 0.8.1
### Overview
Say the module works wherever a surface draws, and bump both manifests, README and USAGE to 0.8.1.

### Required changes
#### 1. Docs wording
- **File**: `README.md`, `context/foundation/tech-stack.md`, `USAGE.md`
- **Goal**: Replace "local, interactive session" / "local sessions" / "tylko Claude Code" wording with: works wherever a surface draws (terminal, desktop app, editor); keep that it is display-only and that stored message, model input, `-p`/SDK runs and Codex are unchanged. `USAGE.md` has no module wording, so only its version line changes.
- **Contract**: README stays Polish, tech-stack stays English; no other sentence changes.

#### 2. Version
- **File**: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md`, `USAGE.md`
- **Goal**: `0.8.0` becomes `0.8.1` in both manifests, in the README version section and in the USAGE version line.
- **Contract**: both manifests carry the same version; no other manifest field changes.

### Success criteria
#### Automated
- `python3 -c "import json;a=json.load(open('.claude-plugin/plugin.json'))['version'];b=json.load(open('.codex-plugin/plugin.json'))['version'];assert a==b=='0.8.1'"`
- `grep -q '^`0.8.1`$' README.md && grep -q 'wersji `0.8.1`' USAGE.md && ! grep -rq '0\.8\.0' README.md USAGE.md .claude-plugin .codex-plugin`
- `! grep -qE 'lokalnej, interaktywnej|tylko Claude Code' README.md && ! grep -q 'in local sessions' context/foundation/tech-stack.md`
- `claude plugin validate .` passes and `claude plugin test .` passes
- `git diff --quiet main -- hooks/hooks.json types .mcp.json skills docs/flow-contract.md`
#### Manual
- AC-05: a real `claude -p` (or SDK) run with the plugin installed, with a skill reply ending in the block, prints the full block and `Status:` line, identical to a run without the plugin; verify before merging
- AC-06: the plugin installs from the marketplace at 0.8.1 and `/rs-result` exists; if not, do not merge this PR and report instead of releasing

## Testing Strategy
Unit tests through `claude plugin test .` (the `claude-code/testing` kit with a stand-in terminal) cover fence variants, surfaces, streaming and the toggle; `claude plugin validate .` checks manifests and wiring. Server and marketplace behaviour needs a human (Manual rows).

## References
- Issue: `change.md` (issue #24, reference implementation in its technical notes)
- Prior change: `context/archive/2026-12-01-hide-rs-result-block/plan.md`
- Files: `hooks/register.tsx`, `tests/register.test.tsx`, `README.md:10,124`, `USAGE.md:196`, `context/foundation/tech-stack.md:13`

## Progress

### Phase 1: Module without the gate, wider fences, tests
#### Automated
- [x] 1.1 `claude plugin test .` passes with 12 tests and 0 failures — f1ad3f2
- [x] 1.2 `claude plugin validate .` passes — f1ad3f2
- [x] 1.3 `! grep -qE 'isLocal|isInteractive|surface' hooks/register.tsx` — f1ad3f2
- [x] 1.4 `! grep -q 'never started' tests/register.test.tsx && ! grep -q 'SDK session' tests/register.test.tsx` — f1ad3f2
- [x] 1.5 The three new tests fail against the 0.8.0 module (`git show main:hooks/register.tsx`) and pass with the fix — f1ad3f2
- [x] 1.6 `git diff --quiet main -- hooks/hooks.json types .mcp.json skills docs/flow-contract.md` — f1ad3f2
#### Manual
- [ ] 1.7 In a session started like the desktop app, the block is hidden under every fence variant and `/rs-result` exists and toggles (AC-01, AC-03)

### Phase 2: Docs wording and release 0.8.1
#### Automated
- [x] 2.1 `python3 -c "import json;a=json.load(open('.claude-plugin/plugin.json'))['version'];b=json.load(open('.codex-plugin/plugin.json'))['version'];assert a==b=='0.8.1'"` — 36af26c
- [x] 2.2 `grep -q '^`0.8.1`$' README.md && grep -q 'wersji `0.8.1`' USAGE.md && ! grep -rq '0\.8\.0' README.md USAGE.md .claude-plugin .codex-plugin` — 36af26c
- [x] 2.3 `! grep -qE 'lokalnej, interaktywnej|tylko Claude Code' README.md && ! grep -q 'in local sessions' context/foundation/tech-stack.md` — 36af26c
- [x] 2.4 `claude plugin validate .` passes and `claude plugin test .` passes — 36af26c
- [x] 2.5 `git diff --quiet main -- hooks/hooks.json types .mcp.json skills docs/flow-contract.md` — 36af26c
#### Manual
- [ ] 2.6 AC-05: a real `claude -p` / SDK run with the plugin installed prints the full block and `Status:` line, identical to a run without the plugin
- [ ] 2.7 AC-06: the plugin installs from the marketplace at 0.8.1 and `/rs-result` exists
