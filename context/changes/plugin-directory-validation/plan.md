# Plugin directory validation — Implementation Plan

## Overview
Make `claude plugin validate --profile directory --strict .` pass apart from the icon: add the MIT licence, a privacy policy URL and a marketplace description, and release 0.8.2. Packaging metadata only; skills, `.mcp.json` and the hooks module do not change.

## Current State Analysis
- Baseline run (Claude Code 2.1.337, available locally as `claude`): `--profile directory` fails on `LICENSE_MISSING`; `--strict` adds `PRIVACY_URL_MISSING`, `ICON_MISSING` and the marketplace `description` warning.
- No `LICENSE` file at the repo root; `.claude-plugin/plugin.json` has no `license` or `privacyPolicyUrl` (`.claude-plugin/plugin.json:1-11`).
- `.claude-plugin/marketplace.json:1-12` has `description` only on the plugin entry, not top level.
- Version `0.8.1` appears in `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:124` and `USAGE.md:196`; nowhere else outside `context/archive/` (`.agents/plugins/marketplace.json` has no version).
- The issue's fifth finding is not a warning. Verified with `--json`: `types ./types/index.d.ts declares on $: nothing (no EngineInterface member)` is in `contents[0].notes`, not in `directory.findings`, and it does not affect the exit code. With the planned changes applied in a scratch copy the only finding is `ICON_MISSING` (`directory.findings[0].code`), and `--strict` exits 1 only because of it.
- `claude plugin test .` passes today (12 tests in `tests/register.test.tsx`).
- `README.md` and `USAGE.md` are Polish; `README.md:122-124` is the `## Wersja` section.

## Desired End State
- `LICENSE` (MIT, copyright Rocksoft) at the repo root; `license: "MIT"` in both manifests.
- `privacyPolicyUrl: "https://rocksoft.pl/privacy"` in `.claude-plugin/plugin.json` and a Privacy link to it in `README.md`.
- Marketplace manifest has a top-level `description`.
- Version `0.8.2` in both manifests, `README.md` and `USAGE.md`.
- Directory profile exits 0; strict reports only `ICON_MISSING`; the module tests pass and `hooks/`, `types/`, `tests/`, `skills/`, `.mcp.json` are byte-identical to `main`.

### Key discoveries
- The `types/index.d.ts` "warning" is an informational note; leaving the file untouched satisfies AC-02 and AC-03 with zero behaviour risk (`types/index.d.ts:3-7`).
- The validator accepts `license` and `privacyPolicyUrl` in `plugin.json` without an unrecognized-field warning (checked in a scratch copy).
- The validator does not read `.codex-plugin/plugin.json`; Codex's manifest schema has a top-level `license` field, so it is added there too.

## What we're NOT doing
- No icon (supplied by the client separately), no privacy page, no change to skills, `.mcp.json`, `hooks/` or the rs-result hiding behaviour.
- No change to `types/index.d.ts` (see Key discoveries) and no Codex `interface.privacyPolicyURL` (not asked for, widens the Codex contract).
- No change to `.agents/plugins/marketplace.json` (no version, no description slot asked for).

## Implementation Approach
One increment, one phase: every edit is small packaging metadata in six files, and shares one verification (the validator). Alternatives considered: adding an `EngineInterface` member to `types/index.d.ts` to silence the note was rejected, because the note is not a finding and the change would touch the hooks module's contract for no gain; splitting into two increments (licence, then privacy/version) was rejected as the validator only goes green when all are present.

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Directory-ready plugin manifests | 1 | — | no | in-progress | — |

## Phase 1: Directory-ready plugin manifests

### Overview
Add the licence, privacy policy URL, marketplace description and version 0.8.2.

### Required changes
#### 1. Licence file
- **File**: `LICENSE`
- **Goal**: The directory requires a licence; MIT was chosen by the issue.
- **Contract**: Standard MIT text, `Copyright (c) 2026 Rocksoft`.

#### 2. Claude plugin manifest
- **File**: `.claude-plugin/plugin.json`
- **Goal**: Declare licence, privacy policy and the new version.
- **Contract**: `"version": "0.8.2"`, `"license": "MIT"`, `"privacyPolicyUrl": "https://rocksoft.pl/privacy"`; all other keys (including `types`) unchanged.

#### 3. Codex plugin manifest
- **File**: `.codex-plugin/plugin.json`
- **Goal**: Keep the two manifests in step.
- **Contract**: `"version": "0.8.2"`, `"license": "MIT"`; nothing else changes.

#### 4. Marketplace manifest
- **File**: `.claude-plugin/marketplace.json`
- **Goal**: Clear the "No marketplace description" warning.
- **Contract**: top-level `"description"` string (one sentence, English like the existing plugin entry); `plugins[0]` unchanged.

#### 5. README
- **File**: `README.md`
- **Goal**: A Privacy link the directory and users can find, and the new version.
- **Contract**: a short `## Prywatność` section with a link labelled `Privacy` to `https://rocksoft.pl/privacy` (and a one-line licence mention pointing to `LICENSE`), placed before `## Wersja`; the `## Wersja` value becomes `0.8.2`.

#### 6. Usage guide
- **File**: `USAGE.md`
- **Goal**: Version mention stays true.
- **Contract**: the closing line names version `0.8.2`.

### Success criteria
#### Automated
- LICENSE exists, is the MIT text and names Rocksoft: `test -f LICENSE && grep -q '^MIT License' LICENSE && grep -qi 'copyright.*rocksoft' LICENSE`
- Manifests carry the new fields and are valid JSON: `python3 -c "import json;c=json.load(open('.claude-plugin/plugin.json'));x=json.load(open('.codex-plugin/plugin.json'));m=json.load(open('.claude-plugin/marketplace.json'));assert c['license']==x['license']=='MIT' and c['privacyPolicyUrl']=='https://rocksoft.pl/privacy' and c['version']==x['version']=='0.8.2' and m['description'].strip()"`
- README links the privacy page and no manifest or doc still names 0.8.1: `grep -q 'https://rocksoft.pl/privacy' README.md && grep -q '0\.8\.2' README.md USAGE.md && ! grep -rn '0\.8\.1' .claude-plugin .codex-plugin README.md USAGE.md`
- Directory profile passes: `claude plugin validate --profile directory .` exits 0
- Strict validation reports only ICON_MISSING: `claude plugin validate --profile directory --strict --json . | python3 -c "import sys,json;d=json.load(sys.stdin);assert [f['code'] for f in d['directory']['findings']]==['ICON_MISSING'] and not d['contents'][0].get('warnings')"`
- Module tests pass: `claude plugin test .` reports 12 pass, 0 fail
- Hooks, types, tests, skills and MCP config are unchanged: `git diff --quiet main -- hooks types tests skills .mcp.json`
#### Manual
- The PR description says the local validator does not apply the directory's rules for hooks modules (`hooks/register.tsx`), so the developer portal's validation must still confirm them, and that https://rocksoft.pl/privacy must exist before submission

## Testing Strategy
The validator (directory profile, plain and strict) is the acceptance test; `claude plugin test .` (`tests/register.test.tsx`) plus the byte-identical diff of `hooks/`, `types/`, `tests/`, `skills/` and `.mcp.json` prove AC-03. No new tests: there is no new behaviour.

## References
- Issue: `change.md` (#28); `context/foundation/tech-stack.md` (Commands); baseline and scratch-copy validator runs described under Current State Analysis.

## Progress

### Phase 1: Directory-ready plugin manifests
#### Automated
- [x] 1.1 LICENSE exists, is the MIT text and names Rocksoft — cb4480a
- [x] 1.2 Manifests carry the new fields and are valid JSON — cb4480a
- [x] 1.3 README links the privacy page and no manifest or doc still names 0.8.1 — cb4480a
- [x] 1.4 Directory profile passes: `claude plugin validate --profile directory .` exits 0 — cb4480a
- [x] 1.5 Strict validation reports only ICON_MISSING — cb4480a
- [x] 1.6 Module tests pass: `claude plugin test .` reports 12 pass, 0 fail — cb4480a
- [x] 1.7 Hooks, types, tests, skills and MCP config are unchanged — cb4480a
#### Manual
- [ ] 1.8 The PR description notes the hooks-module caveat and the privacy page prerequisite
