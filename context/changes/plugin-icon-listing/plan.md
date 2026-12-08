# Plugin icon for the directory listing — Implementation Plan

## Overview
**Path**: fast
Add the client's icon `.claude-plugin/icon.png` (byte-identical, taken from `origin/assets/koda-icon`), reference it from the Claude manifest and bump the plugin version 0.10.0 to 0.10.1 in both manifests, README and USAGE.
Out of scope: a Codex icon, skills, hooks, `.mcp.json`, `minKodaVersion` in `docs/agents-md-section.md`, `hooks/tests/test_koda_hook.py`.

## Key decisions
| Decision | Choice | Why | Source |
|---|---|---|---|
| Fast path gate 2 | Passes: 5 files, 1 phase, no migration, contract, dependency or security change | `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:145`, `USAGE.md:224` hold the version; the icon is one new file | Auto |
| Research and framing | Skipped | The issue names every file, the source of the icon and the values | Auto |
| `.gitattributes` | Not added | Git does not convert PNG by default (no `core.autocrlf` set, no text attributes); the sha256 check proves the bytes | Auto |
| `icon` path form | `./.claude-plugin/icon.png`, confirmed by the directory validator | The issue gives this form; the validator run is an Automated criterion | Auto |

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Plugin icon and version 0.10.1 | 1 | — | yes | in-progress | — |

## Phase 1: Plugin icon and version 0.10.1
### Overview
The icon file is added, referenced in the Claude manifest, and the version is raised in the four places that state it.

### Required changes
#### 1. Icon, manifest and version
- **File**: `.claude-plugin/icon.png`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md`, `USAGE.md`
- **Goal**: the directory listing shows the icon and every version string reads 0.10.1
- **Contract**: icon bytes unchanged (no re-encode); only the `icon` key and the version strings change; `docs/agents-md-section.md` and `hooks/tests/test_koda_hook.py` untouched

### Success criteria
#### Automated
- `sha256sum .claude-plugin/icon.png` prints 7d9bde9956c24f5e84e6e3d987ebd375b6b5c511029b4255a172648db9439186 and the file is 27476 bytes
- `claude plugin validate --profile directory --strict --json .` reports no ICON_MISSING
- Only the two manifests, README.md and USAGE.md changed their version to 0.10.1 and no other file outside docs/agents-md-section.md and hooks/tests/test_koda_hook.py carries 0.10.0
- `python3 -m unittest discover -s hooks/tests` exits 0
#### Manual
- The Claude plugin directory listing shows the Rocksoft icon after the plugin is saved or submitted in the developer portal

## Progress

### Phase 1: Plugin icon and version 0.10.1
#### Automated
- [x] 1.1 `sha256sum .claude-plugin/icon.png` prints 7d9bde9956c24f5e84e6e3d987ebd375b6b5c511029b4255a172648db9439186 and the file is 27476 bytes — 2408b69
- [x] 1.2 `claude plugin validate --profile directory --strict --json .` reports no ICON_MISSING — 2408b69
- [x] 1.3 Only the two manifests, README.md and USAGE.md changed their version to 0.10.1 and no other file outside docs/agents-md-section.md and hooks/tests/test_koda_hook.py carries 0.10.0 — 2408b69
- [x] 1.4 `python3 -m unittest discover -s hooks/tests` exits 0 — 2408b69
#### Manual
- [ ] 1.5 The Claude plugin directory listing shows the Rocksoft icon after the plugin is saved or submitted in the developer portal
