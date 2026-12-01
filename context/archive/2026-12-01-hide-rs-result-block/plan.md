# Hide the rs-result JSON block locally — Implementation Plan

## Overview
Give `rocksoft-koda` its first code: a Claude Code hooks module that, in a local interactive session only, removes the `json rs-result` block from the text the transcript draws for an assistant reply, keeps it when it is `blocked` or has open `questions`, and adds `/rs-result` to show or hide it (hidden by default). Display-only: the stored message, the model's input and every `-p`/SDK run stay as they are. The module is delivered with its types, tests, README and `tech-stack.md`; the version bump 0.7.0 to 0.8.0 is a separate, release-gated increment (FR-008).

## Current State Analysis
- The plugin has no hooks and no code: `git ls-files` shows only Markdown and JSON, no `hooks/` or `types/` directory; `context/foundation/tech-stack.md:11-15` says "None (no source code to compile or run)" and `:30-32` says no build/test commands apply.
- Both manifests are at `0.7.0` (`.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`); the version also appears in `README.md:116` and `USAGE.md:196`. The two marketplace files carry no version (`.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`).
- `.claude-plugin/plugin.json` has no `types` key; the Codex manifest (`.codex-plugin/plugin.json:8-9`) points only at `skills` and `mcpServers`, so it needs no change except the version.
- README is Polish (`README.md:3-11`); its structure tree is at `README.md:86-108` and already lists every top-level path, so `hooks/` and `types/` must be added; line 11 ("does not read or write files on the client's computer") stays true for the module.
- The local `claude` CLI (2.1.333) has `claude plugin validate <path>` and `claude plugin test [dir]` (runs every `*.test.ts(x)` under the dir with a `claude-code/testing` kit), so the module's checks can be Automated here. Not verifiable on this machine: marketplace install on a clean Claude Code (AC-06), Claude Desktop and Codex (AC-08).
- Assumption to verify at implementation: the `claude-code` module API and the `claude-code/testing` kit match the issue's reference implementation (it is stated as tested 11/11 with `claude plugin validate` passing); only its behaviours, not its test source, are given.

## Desired End State
A Koda client running Claude Code locally sees replies from rs-* skills without the `json rs-result` block (the `Status:` line stays); a `blocked` block or one with open `questions` stays visible; other JSON blocks are untouched; `/rs-result` toggles and says which mode is active; `-p`/SDK output, the stored message and the model's input are identical to today. Codex and Claude chat ignore the module. Versions are `0.8.0` in both manifests only after the marketplace-install check passed.

### Key discoveries
- Nothing under `skills/`, `.mcp.json` or `docs/flow-contract.md` changes (issue constraints); verified as `git diff --quiet` criteria.
- The only manifest change besides the version is `"types": "./types/index.d.ts"` in `.claude-plugin/plugin.json` (issue open question, last bullet); the Codex manifest keeps the version-only change (issue non-goals).
- The module registers `/rs-result` only when `isInteractive && surface !== null`, so `-p`/SDK do nothing (FR-005); fail-open is built in: any non-match returns `next(e)` unchanged.

## What we're NOT doing
- Changing the rs-skills contract or its Stop hook; `build_bundle.py`, `update_client_repos.py`; `cezar`, `N8N Hosting`, `RS MCP Gateway`.
- Hiding anything other than the `rs-result` block; Codex support for the module.
- A separate marketplace plugin for the module.
- Editing `.mcp.json`, `skills/`, `docs/flow-contract.md`, the manifest descriptions or the marketplace files.
- Choosing a license for the new code (open question in the issue, left open) and relaxing FR-002 (blocked/asking blocks stay visible until it is confirmed that skills restate `questions` in plain text).
- Deferring the toggle: everything is must-have for now.

## Implementation Approach
Use the issue's tested reference implementation as the basis, unchanged in behaviour: `hooks/hooks.json` (`{ "modules": ["./register.tsx"] }`), `hooks/register.tsx` (a line-based fence scanner `clean`, the `needsClient` test for `blocked`/non-empty `questions`, the unclosed-fence rule for streaming, a `session.start` handler that sets the local-session flag and registers the command, a `command.run` toggle, a `ui.render` handler on `AssistantMessage`) and `types/index.d.ts` (the `PluginState` contract). Tests are written one per behaviour listed in the issue (11) as `tests/register.test.tsx`, run by `claude plugin test`. A line-based scanner beat a single regex because the block may be unclosed while streaming and a lone fence must not swallow later text.

The version bump is a separate stacked increment, because FR-008 forbids it before the marketplace-install verification and the verification cannot run in an autonomous run (it needs a clean interactive Claude Code, and the Claude Desktop and Codex checks need those hosts). Increment 1 changes behaviour but not the version, so it does not release by itself (assumption: installed clients update on a version change); increment 2 holds only the version lines and the two Manual release-gate rows, is `User-visible: yes` so its PR waits for a human, and its PR description tells the reviewer not to merge until AC-06 passes. AC-06 can be run against increment 1's branch (or main after merge) before increment 2 is merged.

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Hide-rs-result module, toggle, docs | 1-2 | — | yes | done | — |
| 2 | Release gate and version bump to 0.8.0 | 3 | 1 | yes | in-progress | — |

## Critical Implementation Details
- **Release gate (FR-008, AC-06).** The Manual rows 3.5 and 3.6 are the gate; the Automated rows 3.1-3.4 only check the bump is consistent. rs-implement cannot verify Manual rows, so they stay `[ ]` and surface as `manual-pending`; the gate is enforced by the human: merge increment 2's PR only after AC-06 passed, and if it fails stop and report instead (the bump then stays unmerged and the version stays 0.7.0).
- **Streaming.** A block that later turns out `blocked` is hidden while the fence is open and appears when complete: accepted flicker (issue open question), not to be "fixed".
- **Fail open.** Any case the scanner cannot classify keeps the text as written; no network, no files read or written (NFR).

## Phase 1: Module, types and tests
### Overview
Add the hooks module, its state contract, the manifest `types` key and the tests.

### Required changes
#### 1. Hooks module
- **File**: `hooks/hooks.json`, `hooks/register.tsx`
- **Goal**: Register the module and implement the display-only rewrite of `AssistantMessage` text: remove fenced `json`/`jsonc`/`json5` blocks that are named `rs-result` or that carry `"skill": "rs-…"` plus a `status` key, unless `blocked` or non-empty `questions`; hide an unclosed fence while it still looks like an rs-result; leave summary renders and the `shown` mode untouched; register `/rs-result` only in a local interactive session; toggling replies with a one-line message naming the active mode (hidden mode mentions that Ctrl+O still shows the stored message).
- **Contract**: `{ "modules": ["./register.tsx"] }`; `export const register: Register`; state atom `{ plugin: 'hide-rs-result', key: 'isShown' }` default `false`; handlers on `session.start`, `command.run` (`rs-result`) and `ui.render` (`AssistantMessage`); never modifies the stored message or what is sent to the model; returns `next(e)` unchanged on any non-match or non-local session.

#### 2. State contract and manifest
- **File**: `types/index.d.ts`, `.claude-plugin/plugin.json`
- **Goal**: Declare `RsResultMode` and the `PluginState['hide-rs-result']` shape; point the Claude manifest at the types.
- **Contract**: `"types": "./types/index.d.ts"` added to `.claude-plugin/plugin.json`; version stays `0.7.0` in this increment; the Codex manifest is not touched.

#### 3. Tests
- **File**: `tests/register.test.tsx`
- **Goal**: One test per behaviour: full block hidden and `Status:` kept; malformed block (no opening brace) hidden; ordinary JSON visible; unclosed fence hidden while streaming and shown once it proves ordinary; `/rs-result` toggles and reports the mode; contract block (`json rs-result`, no `summary`) hidden; `json rs-result` fence hidden from its opening line; JSON with `status` but no rs-* skill visible; `-p`/SDK session leaves every block untouched; a session that never started hides nothing; blocked block and block with open `questions` stay visible.
- **Contract**: runs under `claude plugin test .` with the kit from `claude-code/testing`; if the kit's API differs from the reference, adapt the test code, not the behaviours.

### Success criteria
#### Automated
- `test -f hooks/hooks.json && test -f hooks/register.tsx && test -f types/index.d.ts && test -f tests/register.test.tsx`
- `python3 -c "import json;assert json.load(open('hooks/hooks.json'))['modules']==['./register.tsx']"`
- `python3 -c "import json;assert json.load(open('.claude-plugin/plugin.json'))['types']=='./types/index.d.ts'"`
- `claude plugin validate .` passes
- `claude plugin test .` passes, covering all eleven behaviours listed for tests/register.test.tsx
- `git diff --quiet main -- .mcp.json skills docs/flow-contract.md .codex-plugin .agents .claude-plugin/marketplace.json`
#### Manual
- In a local interactive session started with `claude --plugin-dir .`, a skill reply ending in a `ready` block shows the text and `Status:` without the block, a `blocked` block stays visible, and `/rs-result` toggles it (AC-01, AC-02, AC-07)

## Phase 2: Documentation
### Overview
Document the module for clients and in the project's stack file.

### Required changes
#### 1. README
- **File**: `README.md`
- **Goal**: In Polish, in the existing style: a bullet under "Co zawiera" saying what the module hides (the `rs-result` JSON block in replies), that it works only locally in an interactive Claude Code session and changes only what is drawn (Ctrl+O, the model, `-p`/SDK, Codex and Claude chat unaffected), that `blocked` blocks and blocks with questions stay visible, and how `/rs-result` works; add `hooks/`, `types/` and `tests/` to the structure tree. Leave the `## Wersja` value at `0.7.0` here.
- **Contract**: no change to the install sections.

#### 2. Tech stack
- **File**: `context/foundation/tech-stack.md`
- **Goal**: Replace the "no code" statements: TypeScript/TSX for the Claude Code hooks module (`hooks/register.tsx`, `types/index.d.ts`, `tests/`), Commands (`claude plugin validate .`, `claude plugin test .`), Tooling note that the Claude manifest carries `types`, and bump `updated:` to today.
- **Contract**: skills remain Markdown, manifests JSON; Open Stack Questions unchanged.

### Success criteria
#### Automated
- `grep -q '/rs-result' README.md && grep -q 'hooks/' README.md && grep -q 'types/' README.md`
- `grep -q 'register.tsx' context/foundation/tech-stack.md && grep -q 'claude plugin test' context/foundation/tech-stack.md && grep -q 'claude plugin validate' context/foundation/tech-stack.md`
- `grep -q '^`0.7.0`$' README.md`
- `git diff --quiet main -- .mcp.json skills docs/flow-contract.md USAGE.md`
#### Manual
- A reader of the README finds what is hidden, that it is local and display-only, and how to use `/rs-result`

## Phase 3: Release gate and version bump
### Overview
Bump to `0.8.0` in both manifests and the two documents that state the version; the release gate is the Manual rows.

### Required changes
#### 1. Version
- **File**: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md`, `USAGE.md`
- **Goal**: `0.7.0` becomes `0.8.0` everywhere the version is stated (`plugin.json:3` in both, `README.md` `## Wersja`, `USAGE.md:196`).
- **Contract**: both manifests carry the same version; nothing else in them changes.

### Success criteria
#### Automated
- `python3 -c "import json;a=json.load(open('.claude-plugin/plugin.json'))['version'];b=json.load(open('.codex-plugin/plugin.json'))['version'];assert a==b=='0.8.0'"`
- `grep -q '^`0.8.0`$' README.md && grep -q 'wersji `0.8.0`' USAGE.md && ! grep -rq '0\.7\.0' README.md USAGE.md .claude-plugin .codex-plugin`
- `claude plugin validate .` passes and `claude plugin test .` passes
- `git diff --quiet feat/hide-rs-result-block/1 -- hooks types tests .mcp.json skills docs/flow-contract.md`
#### Manual
- Release gate (AC-06): with the plugin installed from the marketplace on a clean Claude Code, `/rs-result` exists, the block is hidden (AC-01), and `rs-feature`, `rs-status` and the MCP connector work with no new sign-in steps; if any of this fails, do not merge this PR and report instead of releasing
- Other hosts (AC-08): in Claude Desktop chat and in Codex, installation and `rs-feature`/`rs-status` work as today with the module ignored; record the result in the PR (or under open questions if not verified)

## Testing Strategy
`claude plugin test .` is the unit layer, one test per behaviour of the module; `claude plugin validate .` checks the manifests and module wiring; `git diff --quiet` guards protect the files that must not change. Real-session behaviour (AC-01, AC-02, AC-07), marketplace install (AC-06) and other hosts (AC-08) are Manual. AC-03, AC-04, AC-05 are covered by tests where the harness lets a test observe them; AC-05 holds by construction (only the draw render is rewritten).

## Performance Notes
The scanner runs only when the text contains a triple backtick; one pass over the lines per render; no network, no I/O.

## References
- Issue text and reference implementation: `change.md` (issue #21)
- `context/foundation/tech-stack.md`; prior version bump: `context/archive/2026-11-27-koda-post-issue-flows/plan-brief.md`

## Progress

### Phase 1: Module, types and tests
#### Automated
- [x] 1.1 `test -f hooks/hooks.json && test -f hooks/register.tsx && test -f types/index.d.ts && test -f tests/register.test.tsx` — 99eca81
- [x] 1.2 `python3 -c "import json;assert json.load(open('hooks/hooks.json'))['modules']==['./register.tsx']"` — 99eca81
- [x] 1.3 `python3 -c "import json;assert json.load(open('.claude-plugin/plugin.json'))['types']=='./types/index.d.ts'"` — 99eca81
- [x] 1.4 `claude plugin validate .` passes — 99eca81
- [x] 1.5 `claude plugin test .` passes, covering all eleven behaviours listed for tests/register.test.tsx — 99eca81
- [x] 1.6 `git diff --quiet main -- .mcp.json skills docs/flow-contract.md .codex-plugin .agents .claude-plugin/marketplace.json` — 99eca81
#### Manual
- [ ] 1.7 In a local interactive session started with `claude --plugin-dir .`, a skill reply ending in a `ready` block shows the text and `Status:` without the block, a `blocked` block stays visible, and `/rs-result` toggles it (AC-01, AC-02, AC-07)

### Phase 2: Documentation
#### Automated
- [x] 2.1 `grep -q '/rs-result' README.md && grep -q 'hooks/' README.md && grep -q 'types/' README.md` — 552fc96
- [x] 2.2 `grep -q 'register.tsx' context/foundation/tech-stack.md && grep -q 'claude plugin test' context/foundation/tech-stack.md && grep -q 'claude plugin validate' context/foundation/tech-stack.md` — 552fc96
- [x] 2.3 `grep -q '^`0.7.0`$' README.md` — 552fc96
- [x] 2.4 `git diff --quiet main -- .mcp.json skills docs/flow-contract.md USAGE.md` — 552fc96
#### Manual
- [ ] 2.5 A reader of the README finds what is hidden, that it is local and display-only, and how to use `/rs-result`

### Phase 3: Release gate and version bump
#### Automated
- [x] 3.1 `python3 -c "import json;a=json.load(open('.claude-plugin/plugin.json'))['version'];b=json.load(open('.codex-plugin/plugin.json'))['version'];assert a==b=='0.8.0'"` — c303718
- [x] 3.2 `grep -q '^`0.8.0`$' README.md && grep -q 'wersji `0.8.0`' USAGE.md && ! grep -rq '0\.7\.0' README.md USAGE.md .claude-plugin .codex-plugin` — c303718
- [x] 3.3 `claude plugin validate .` passes and `claude plugin test .` passes — c303718
- [x] 3.4 `git diff --quiet feat/hide-rs-result-block/1 -- hooks types tests .mcp.json skills docs/flow-contract.md` — c303718
#### Manual
- [ ] 3.5 Release gate (AC-06): with the plugin installed from the marketplace on a clean Claude Code, `/rs-result` exists, the block is hidden (AC-01), and `rs-feature`, `rs-status` and the MCP connector work with no new sign-in steps; if any of this fails, do not merge this PR and report instead of releasing
- [ ] 3.6 Other hosts (AC-08): in Claude Desktop chat and in Codex, installation and `rs-feature`/`rs-status` work as today with the module ignored; record the result in the PR (or under open questions if not verified)
