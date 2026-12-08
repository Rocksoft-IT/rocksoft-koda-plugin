# OpenAI directory package — Implementation Plan

## Overview
Make the repository able to produce a ZIP that passes the OpenAI Plugin Directory package validation: complete the Codex manifest (listing links, icons, review test cases, release notes), add a build script that assembles and checks the package (hooks excluded, OAuth block for `rocksoft-koda` injected), document the submission, and release 0.10.1. Installs from this repository in Claude and Codex must not change.

## Current State Analysis
- `.codex-plugin/plugin.json:1-23` has `version`, `license`, `author.name`, `interface` with `displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, `capabilities`, `defaultPrompt` (2 items). No `homepage`, `repository`, `author.url`, no `websiteURL`/`supportURL`/`privacyPolicyURL`/`termsOfServiceURL`/`logo`/`composerIcon`, no `extensions`.
- `.mcp.json:1-8` is a bare `{type: http, url}` entry for `rocksoft-koda`; no `extensions`.
- The OpenAI docs (fetched 2026-12-08) confirm the shape the issue assumes: the Codex format keeps `interface` at the manifest root and `review`/`publication` under `extensions["com.openai"]`; `auth` sits on the server entry in `.mcp.json`; `tools_triggered` is a string; negative cases need only `description` and `prompt`; `test_credentials` and `reviewer_instructions` are rejected. ZIP rules from the submission-errors page: plugin root at the archive root or in one top-level directory with no siblings, <= 100 MB compressed, <= 5,000 entries, paths <= 20 segments, forward slashes only, regular files only, images <= 5 MiB, square, 48..4096 px (PNG/JPEG/WebP) or square numeric SVG.
- Verified in scratch copies (Claude Code 2.1.337, codex-cli 0.174.0): an `extensions["com.openai"].auth` key in `.mcp.json` is parsed without complaint by `claude mcp get` and `codex mcp list`; `codex plugin add` installs a manifest that has the new `interface` fields, `extensions` and missing `./assets/*` files; `claude plugin validate --profile directory --strict --json .` still reports only `ICON_MISSING` (`directory.findings`), exit 1. What was not verified, and cannot be here, is whether either client honours the block at sign-in.
- The icon, terms page and support page do not exist (issue open questions); `assets/` is absent.
- Version `0.10.0` appears in `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:145`, `USAGE.md:224`. `docs/agents-md-section.md:67` and `hooks/tests/test_koda_hook.py:259-267` use `0.10.0` as an example `minKodaVersion`, which is unrelated and stays.
- Baselines on `main`: `claude plugin test .` 12 pass; `python3 -m unittest discover -s hooks/tests` 61 tests OK; hooks/skills tree has no symlinks.
- No `.gitignore` at the repo root (`hooks/.gitignore` ignores `__pycache__/` only). No `zip` or `jq` binary on the build machine; `python3` is the declared runtime (`context/foundation/tech-stack.md`).
- Tool names in the issue's test cases (`list_my_issues`, `get_decision_context`, `decide_increment`, `explain_run`, `resume_run`) are not named anywhere in this repository (only `send_feedback` and the `rs-feature` tools are); they come from the issue and are marked draft there.

## Desired End State
- `.codex-plugin/plugin.json` carries the full listing interface, top-level `homepage`/`repository`/`author.url`, and `extensions["com.openai"].review` (5 positive, 3 negative cases, demo-recording placeholder, `commerce: false`) and `.publication.release_notes`.
- `scripts/build-openai-package.sh` produces `dist/rocksoft-koda-openai-0.10.1.zip` once `assets/logo.png` and `assets/icon.png` exist, and stops with a message naming every missing or invalid input otherwise. The ZIP's `.mcp.json` carries the OAuth block; the repository's `.mcp.json` stays byte-identical.
- Version 0.10.1 in both manifests, `README.md` and `USAGE.md`.
- `docs/openai-submission.md` explains the process.
- `hooks/`, `skills/`, `types/`, `tests/`, `.mcp.json`, `.claude-plugin/marketplace.json`, `.agents/` are byte-identical to `main`; only the Claude manifest's version changes.

### Key discoveries
- OpenAI reads the OpenAI settings of a Codex package from `.codex-plugin/plugin.json` (docs: "If it is absent, OpenAI reads those settings from `.codex-plugin/plugin.json`"), so the review and publication blocks can live in the repository manifest as inert metadata.
- The OAuth block is the only part that touches a sign-in path, so it is the only part kept out of the repository (Key decisions in `plan-brief.md`, consult).
- Neither `claude` nor `codex` is needed to build; the build script depends on `python3` standard library only (`zipfile`, `json`, `struct`).

## What we're NOT doing
- No icon image, terms page, support page (supplied separately); the build fails until `assets/logo.png` and `assets/icon.png` exist (AC-04, intended).
- No MCP tool annotations, reviewer account, domain challenge token, `publication.countries`, `brandColor`, translations or onboarding skill.
- No change to skills, `hooks/`, `.mcp.json`, `types/`, marketplace files or any Claude manifest field other than `version`.
- No `JPEG`/`WebP` dimension parsing in the build script: it accepts `.png` and `.svg` icons and rejects other formats with a clear message.

## Implementation Approach
One increment in one area, four phases: (1) manifest metadata and version, (2) the build script with its OAuth data file, (3) unit tests and the stack Commands entry, (4) docs. The OAuth block is injected at build time from a committed data file instead of living in the shared `.mcp.json` (consult: neither client rejects the key, but whether they act on it at sign-in is unverified, and AC-03 forbids any sign-in change). The script is Python behind a thin shell entry point because the machine has no `zip`/`jq`, JSON and image-header checks are needed, and the repo already uses stdlib Python for scripts and tests. The script collects every problem before failing so AC-04's message names all missing inputs at once. It validates the source tree, assembles the ZIP deterministically (sorted entries, fixed timestamps, files only, plugin root at the archive root), then re-opens the ZIP and checks it again, so a `hooks/` path cannot slip in through any route. Alternative rejected: putting the OAuth block in `.mcp.json` as the issue prefers; rejected only because of the unverified sign-in effect.

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | OpenAI directory package | 1-4 | — | yes | in-progress | — |

## Phase 1: Codex manifest metadata and version
### Overview
Add the listing fields, review and publication blocks to the Codex manifest and bump the version everywhere it is carried.

### Required changes
#### 1. Codex plugin manifest
- **File**: `.codex-plugin/plugin.json`
- **Goal**: Satisfy the OpenAI listing requirements for an MCP plugin and carry review and release information inside the package.
- **Contract**:
  - `version` `0.10.1`; new top-level `homepage` `https://rocksoft.pl/koda/`, `repository` `https://github.com/Rocksoft-IT/rocksoft-koda-plugin`, `author.url` `https://rocksoft.pl`.
  - `interface` gains `websiteURL` `https://rocksoft.pl/koda/`, `privacyPolicyURL` `https://rocksoft.pl/koda/privacy-policy/`, `termsOfServiceURL` `https://rocksoft.pl/koda/terms-of-service/`, `supportURL` `https://rocksoft.pl/koda/support/`, `logo` `./assets/logo.png`, `composerIcon` `./assets/icon.png`. `category` stays `Productivity`; existing text fields, `capabilities` and `defaultPrompt` unchanged; no `brandColor`.
  - `extensions["com.openai"].review`: `test_cases.positive` = the 5 cases of the issue (each `description`, `prompt`, `tools_triggered` as a comma-separated string of tool names, `expected_behavior`), `test_cases.negative` = the 3 prompts of the issue (each `description` and `prompt` only), `demo_recording_url` an obvious placeholder URL on `example.com`, `commerce: false`.
  - `extensions["com.openai"].publication.release_notes`: one or two sentences for 0.10.1 (OpenAI directory package, no behaviour change); no `countries`.
  - No `hooks`, `test_credentials` or `reviewer_instructions` key anywhere.

#### 2. Claude plugin manifest
- **File**: `.claude-plugin/plugin.json`
- **Goal**: Keep both manifests on one version.
- **Contract**: only `"version": "0.10.1"` changes.

#### 3. README and usage guide
- **Files**: `README.md`, `USAGE.md`
- **Goal**: The version lines stay true.
- **Contract**: `README.md` `## Wersja` value and `USAGE.md` closing line name `0.10.1`; nothing else in this phase.

### Success criteria
#### Automated
- Manifests are valid JSON and carry the new fields and version: `python3 -c "import json;c=json.load(open('.claude-plugin/plugin.json'));x=json.load(open('.codex-plugin/plugin.json'));i=x['interface'];o=x['extensions']['com.openai'];assert c['version']==x['version']=='0.10.1';assert all(i[k].startswith('https://rocksoft.pl/koda/') for k in ('websiteURL','privacyPolicyURL','termsOfServiceURL','supportURL'));assert i['logo']=='./assets/logo.png' and i['composerIcon']=='./assets/icon.png' and i['category']=='Productivity';assert x['homepage'] and x['repository'] and x['author']['url'];t=o['review']['test_cases'];assert len(t['positive'])==5 and len(t['negative'])==3;assert all(p[k] for p in t['positive'] for k in ('description','prompt','tools_triggered','expected_behavior'));assert o['review']['commerce'] is False and o['publication']['release_notes'] and 'countries' not in o['publication'] and 'hooks' not in x"`
- Documented text limits hold: `python3 -c "import json;x=json.load(open('.codex-plugin/plugin.json'));i=x['interface'];assert len(i['displayName'])<=30 and len(i['shortDescription'])<=30 and len(x['description'])<=1024 and len(i['defaultPrompt'])<=3 and all(len(p)<=128 for p in i['defaultPrompt']) and len(x['keywords'])<=25"`
- No manifest or doc still names 0.10.0 as the plugin version: `grep -q '0\.10\.1' README.md USAGE.md && ! grep -n '0\.10\.0' README.md USAGE.md .claude-plugin .codex-plugin -r`
- Claude directory validation is unchanged from `main`: `claude plugin validate --profile directory --strict --json . | python3 -c "import sys,json;d=json.load(sys.stdin);assert [f['code'] for f in d['directory']['findings']]==['ICON_MISSING']"`
- Claude surfaces are untouched except the version: `git diff --quiet main -- hooks skills types tests .mcp.json .claude-plugin/marketplace.json .agents && git diff main -U0 -- .claude-plugin/plugin.json | grep '^[+-][^+-]' | wc -l` prints `2`
#### Manual
- None.

## Phase 2: Build script
### Overview
A script that validates the sources, assembles the package and re-checks the ZIP.

### Required changes
#### 1. OAuth data file
- **File**: `scripts/openai-mcp-auth.json`
- **Goal**: One committed source for the block injected into the package's `.mcp.json`, kept out of the repository's `.mcp.json`.
- **Contract**: JSON object `{"server": "rocksoft-koda", "auth": {...}}` where `auth` holds exactly the issue's values: `type` `oauth`, `authorizationUrl` `https://mcp.rocksoft.pl/authorize`, `tokenUrl` `https://mcp.rocksoft.pl/token`, `registrationUrl` `https://mcp.rocksoft.pl/register`, `client` `{"mode":"dcr"}`, `baseScopes` `["api://8a265f85-d5a0-4abd-b9be-de7ede6518a2/mcp.access","offline_access"]`. No secrets.

#### 2. Build logic
- **File**: `scripts/build_openai_package.py`
- **Goal**: Produce `dist/rocksoft-koda-openai-<version>.zip` or fail loudly with every problem listed (`build-openai-package: N problem(s):` then one `- ` line per problem, exit 1; success prints the ZIP path, exit 0).
- **Contract**:
  - Functions importable by tests: `collect_problems(root)` returning a list of strings, `build(root, out_dir)` returning the ZIP path or raising a single error carrying all problems; CLI options `--root` (default: the repository containing the script) and `--out-dir` (default `<root>/dist`). Standard library only.
  - Source checks (each failure is a named problem): both manifests are valid JSON objects; versions equal and `\d+\.\d+\.\d+`; Codex manifest has no `hooks` key; required `interface` fields present and non-empty (`displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, `capabilities`, `websiteURL`, `supportURL`, `privacyPolicyURL`, `termsOfServiceURL`, `logo`, `composerIcon`); limits `displayName` <= 30, `shortDescription` <= 30, `longDescription` <= 4000, `developerName` <= 80, root `description` <= 1024, `keywords` <= 25, `defaultPrompt` <= 3 items of <= 128, `capabilities` <= 20 items of <= 120, listing URLs HTTPS without credentials and <= 1024 chars, `brandColor` (when present) `#RRGGBB`; `review.test_cases` has exactly 5 positive (each with non-empty `description`, `prompt`, `tools_triggered`, `expected_behavior`) and 3 negative (each `description`, `prompt`); no `test_credentials`/`reviewer_instructions`; `.mcp.json` valid with the `rocksoft-koda` entry present (the injection fails, never silently no-ops, when the entry is missing); the data file's `auth` is complete for `dcr` (HTTPS URLs, `client.mode`, `registrationUrl`); `skills/` exists, has no symlinks and each skill directory has a `SKILL.md`; `LICENSE` and `README.md` exist; `logo` and `composerIcon` exist, are `.png` or `.svg`, <= 5 MiB, square and 48..4096 px (PNG read from the IHDR chunk, SVG from numeric `viewBox` or `width`/`height`), and the PNG extension matches the PNG signature. A `example.com` `demo_recording_url` prints a warning on stderr but does not fail.
  - Assembly: ZIP root is the plugin root; members are exactly `.codex-plugin/plugin.json` (verbatim), `.mcp.json` (repository file with `extensions["com.openai"].auth` set on the server entry from the data file), `skills/**`, `assets/**`, `LICENSE`, `README.md`; regular files only, sorted, fixed timestamp, forward slashes, no directory entries.
  - Post-build check on the written ZIP: re-open it, assert the allowed member set, no path segment named `hooks` and none of `tests`, `types`, `context`, `docs`, `.claude-plugin`, `.agents`, `dist`, at most 5,000 entries, paths <= 20 segments, compressed size <= 100 MB, uncompressed <= 512 MiB; parse the packaged manifests again. On failure the partial ZIP is deleted.

#### 3. Shell entry point and ignore rule
- **Files**: `scripts/build-openai-package.sh`, `.gitignore`
- **Goal**: The documented command from the issue, and `dist/` never committed.
- **Contract**: the shell script is executable, `set -euo pipefail`, runs the Python module with `python3` and passes arguments through; `.gitignore` at the repository root contains `dist/`.

### Success criteria
#### Automated
- Entry point is executable and shell-valid: `test -x scripts/build-openai-package.sh && bash -n scripts/build-openai-package.sh && python3 -m py_compile scripts/build_openai_package.py`
- AC-04 on the repository as it is today (no assets): `scripts/build-openai-package.sh --out-dir "$(mktemp -d)"` exits non-zero, its output names `assets/logo.png` and `assets/icon.png`, and no ZIP is written (to be run while the repository has no `assets/` directory; once the client adds the images, this row is replaced by the unit test)
- `dist/` is ignored: `git check-ignore -q dist/x.zip`
- The data file matches the issue values and holds no secret: `python3 -c "import json;a=json.load(open('scripts/openai-mcp-auth.json'));assert a['server']=='rocksoft-koda' and a['auth']['type']=='oauth' and a['auth']['client']=={'mode':'dcr'} and a['auth']['baseScopes'][1]=='offline_access'"`
#### Manual
- None.

## Phase 3: Tests and stack commands
### Overview
Unit tests for the build script on a generated fixture tree, and the new command in the stack record.

### Required changes
#### 1. Build script tests
- **File**: `scripts/tests/test_build_openai_package.py`
- **Goal**: Prove AC-01, AC-02 and AC-04 and the "repository installs unchanged" guarantee without needing the real icon.
- **Contract**: stdlib `unittest`; each test builds a temporary fixture root by copying the repository's `.codex-plugin/plugin.json`, `.mcp.json`, `skills/`, `LICENSE`, `README.md`, `scripts/openai-mcp-auth.json` and writing generated square PNGs (`zlib` + `struct`) as `assets/logo.png` and `assets/icon.png`. Cases: a good fixture builds a ZIP named `rocksoft-koda-openai-<version>.zip` whose member set is exactly the allowed one, contains no `hooks` path and none of the excluded directories, whose `.mcp.json` carries the OAuth block with the issue's values and whose `.codex-plugin/plugin.json` has 5 positive / 3 negative cases with all four fields on every positive; the repository's own `.mcp.json` has no `extensions` key (pins the consult decision); the build is reproducible (two builds, identical bytes); failures name what is wrong for: missing logo, missing icon, non-square or < 48 px icon, invalid JSON manifest, missing `interface.websiteURL`, over-long `displayName`, 4 positive cases, a missing negative `prompt`, version mismatch between manifests, a `hooks` key in the manifest, a `hooks/` file inside `skills/`, a symlink in `skills/`, `.mcp.json` without the `rocksoft-koda` entry; the placeholder demo URL only warns.
- **Command**: `python3 -m unittest discover -s scripts/tests`.

#### 2. Stack record
- **File**: `context/foundation/tech-stack.md`
- **Goal**: Record the new script and its test command where the project's commands live.
- **Contract**: `## Commands` gains the build command and the test command above; `## Languages & Runtimes` Python line mentions `scripts/` (stdlib only); `updated` set to today. No other change.

### Success criteria
#### Automated
- Build script tests pass: `python3 -m unittest discover -s scripts/tests`
- Hook script tests still pass (61): `python3 -m unittest discover -s hooks/tests`
- Module tests still pass: `claude plugin test .` reports 12 pass, 0 fail
- Stack record names the commands: `grep -q 'build-openai-package' context/foundation/tech-stack.md && grep -q 'scripts/tests' context/foundation/tech-stack.md`
#### Manual
- None.

## Phase 4: Submission docs
### Overview
Explain the submission to the next person, and list the new files in the README.

### Required changes
#### 1. Submission guide
- **File**: `docs/openai-submission.md`
- **Goal**: One page a maintainer can follow without the issue.
- **Contract**: English (like the other docs). Sections: what the package contains and what it leaves out (hooks and why, with the OpenAI rule quoted in one sentence); prerequisites (`assets/logo.png`, `assets/icon.png`, terms and support pages live, demo recording URL replaced, `publication.countries` decision); how to build (`scripts/build-openai-package.sh`, output path, what failure messages mean, `python3` only); that the OAuth block is injected from `scripts/openai-mcp-auth.json` and why it is not in `.mcp.json`; that reviewer credentials go only in the OpenAI dashboard under Review details, never in the ZIP or the repository (the portal rejects `test_credentials` and `reviewer_instructions`); the domain challenge served as plain text at `https://mcp.rocksoft.pl/.well-known/openai-apps-challenge` (exact token, no JSON); the publishing project must use global (not EU) data residency; version bump rule (both manifests, README, USAGE); links to the four OpenAI docs pages. No secrets or tokens.

#### 2. README
- **File**: `README.md`
- **Goal**: Discoverability, in the README's Polish.
- **Contract**: the `## Struktura` tree lists `scripts/` (with `tests/`), `docs/openai-submission.md` and `.gitignore`/`dist/` is not required there; one short paragraph or bullet near the docs links pointing to `docs/openai-submission.md` for the OpenAI directory package. No change to install instructions.

### Success criteria
#### Automated
- The guide covers each required topic: `grep -q 'build-openai-package' docs/openai-submission.md && grep -q 'Review details' docs/openai-submission.md && grep -q '.well-known/openai-apps-challenge' docs/openai-submission.md && grep -qi 'data residency' docs/openai-submission.md && grep -qi 'hooks' docs/openai-submission.md`
- The guide holds no credential-like text: `! grep -Ein 'password|secret *[:=]|bearer [a-z0-9]|client_secret' docs/openai-submission.md`
- README points to the guide: `grep -q 'docs/openai-submission.md' README.md`
- Nothing outside the plan's file set changed: `git diff --name-only main | grep -vE '^(context/|docs/openai-submission.md|scripts/|\.gitignore|\.codex-plugin/plugin.json|\.claude-plugin/plugin.json|README.md|USAGE.md)$'` prints nothing
#### Manual
- Someone who did not follow the issue can build and submit using only the guide (reviewer judgement from the diff).

## Testing Strategy
Unit tests (`scripts/tests`) cover the build script on a generated fixture, since the real icons do not exist; phase 1 criteria check the manifests directly; the Claude validator, `claude plugin test .` and the hook tests prove the repository installs are unchanged (AC-03). The real build with the real icon cannot run until the client supplies it; that is AC-04's intended behaviour and the PR note.

## Performance Notes
Not relevant (a build of a few dozen small files).

## Migration Notes
None; no data or schema change.

## References
- Issue: `change.md` (#32); OpenAI docs: `https://developers.openai.com/plugins/deploy/submission`, `.../submission-errors`, `.../plugins/guides/submit-claude-plugin`, `https://developers.openai.com/codex/plugins/build`.
- Precedents: `context/archive/2026-12-08-plugin-directory-validation/` (version bump, validator criteria), `context/archive/2026-11-19-codex-support/` (Codex manifest, isolated `CODEX_HOME` checks).
- Key files: `.codex-plugin/plugin.json`, `.mcp.json`, `.claude-plugin/plugin.json`, `context/foundation/tech-stack.md`.

## Progress

### Phase 1: Codex manifest metadata and version
#### Automated
- [x] 1.1 Manifests are valid JSON and carry the new fields and version — 1acce35
- [x] 1.2 Documented text limits hold — 1acce35
- [x] 1.3 No manifest or doc still names 0.10.0 as the plugin version — 1acce35
- [x] 1.4 Claude directory validation is unchanged from main — 1acce35
- [x] 1.5 Claude surfaces are untouched except the version — 1acce35

### Phase 2: Build script
#### Automated
- [x] 2.1 Entry point is executable and shell-valid — ef50096
- [x] 2.2 AC-04 on the repository as it is today (no assets) — ef50096
- [x] 2.3 dist/ is ignored — ef50096
- [x] 2.4 The data file matches the issue values and holds no secret — ef50096

### Phase 3: Tests and stack commands
#### Automated
- [x] 3.1 Build script tests pass — 896be1e
- [x] 3.2 Hook script tests still pass (61) — 896be1e
- [x] 3.3 Module tests still pass — 896be1e
- [x] 3.4 Stack record names the commands — 896be1e

### Phase 4: Submission docs
#### Automated
- [x] 4.1 The guide covers each required topic — f3ce580
- [x] 4.2 The guide holds no credential-like text — f3ce580
- [x] 4.3 README points to the guide — f3ce580
- [x] 4.4 Nothing outside the plan's file set changed — f3ce580
#### Manual
- [ ] 4.5 Someone who did not follow the issue can build and submit using only the guide
