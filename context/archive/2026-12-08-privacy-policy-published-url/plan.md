# Point the plugin to the published privacy policy — Implementation Plan

## Overview
**Path**: fast
Replace the placeholder privacy URL `https://rocksoft.pl/privacy` with the published `https://rocksoft.pl/koda/privacy-policy/` in the Claude manifest and the README, and release 0.8.3 (metadata-only change, versioned like the 0.8.2 packaging change).
Out of scope: policy text, a Codex `privacyPolicyURL`, skills, `.mcp.json`, `hooks/`.

## Key decisions
| Decision | Choice | Why | Source |
|---|---|---|---|
| Fast path gate 2 | Passes: 4 files, 1 phase, no migration, schema, contract, dependency or security change | `.claude-plugin/plugin.json:5` and `README.md:124` hold the URL; version lines are in `.codex-plugin/plugin.json:3`, `.claude-plugin/plugin.json:3`, `README.md:128`, `USAGE.md:196` | Auto |
| Research and framing | Skipped | Every value to change is stated in the issue and grep shows no other reference outside `context/` | Auto |
| Version bump 0.8.2 to 0.8.3 | Bump in both manifests, `README.md` and `USAGE.md` | The previous packaging-metadata change (`context/archive/2026-12-08-plugin-directory-validation/plan.md:4`) released 0.8.2 the same way; `tech-stack.md:41` says both manifests carry the same version | Auto |

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Point to the published privacy policy, release 0.8.3 | 1 | — | no | in-progress | — |

## Phase 1: Point to the published privacy policy, release 0.8.3
### Overview
The manifest and the README link the placeholder URL; both move to the published page and the version moves to 0.8.3 everywhere it is stated.

### Required changes
#### 1. Privacy URL and version
- **File**: `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md`, `USAGE.md`
- **Goal**: `privacyPolicyUrl` and the README `Privacy` link target `https://rocksoft.pl/koda/privacy-policy/`; version `0.8.3` in both manifests, `README.md` `## Wersja` and `USAGE.md` closing line
- **Contract**: no other key, text or structure changes

### Success criteria
#### Automated
- `python3 -c "import json;c=json.load(open('.claude-plugin/plugin.json'));x=json.load(open('.codex-plugin/plugin.json'));assert c['privacyPolicyUrl']=='https://rocksoft.pl/koda/privacy-policy/' and c['version']==x['version']=='0.8.3'"` exits 0
- `grep -q '\[Privacy\](https://rocksoft.pl/koda/privacy-policy/)' README.md && ! grep -rqE 'rocksoft\.pl/privacy([^-]|$)' README.md USAGE.md .claude-plugin .codex-plugin skills hooks .mcp.json` exits 0
- `grep -q '^`0.8.3`$' README.md && grep -q 'wersji `0.8.3`' USAGE.md && ! grep -rq '0\.8\.2' README.md USAGE.md .claude-plugin .codex-plugin` exits 0
- `claude plugin validate --profile directory --strict .` reports no `PRIVACY_URL_MISSING` and no finding other than the known `ICON_MISSING`
#### Manual
- The `Privacy` link in the README opens the published policy page

## Progress

### Phase 1: Point to the published privacy policy, release 0.8.3
#### Automated
- [x] 1.1 `python3 -c "import json;c=json.load(open('.claude-plugin/plugin.json'));x=json.load(open('.codex-plugin/plugin.json'));assert c['privacyPolicyUrl']=='https://rocksoft.pl/koda/privacy-policy/' and c['version']==x['version']=='0.8.3'"` exits 0 — e9c877d
- [x] 1.2 `grep -q '\[Privacy\](https://rocksoft.pl/koda/privacy-policy/)' README.md && ! grep -rqE 'rocksoft\.pl/privacy([^-]|$)' README.md USAGE.md .claude-plugin .codex-plugin skills hooks .mcp.json` exits 0 — e9c877d
- [x] 1.3 `grep -q '^`0.8.3`$' README.md && grep -q 'wersji `0.8.3`' USAGE.md && ! grep -rq '0\.8\.2' README.md USAGE.md .claude-plugin .codex-plugin` exits 0 — e9c877d
- [x] 1.4 `claude plugin validate --profile directory --strict .` reports no `PRIVACY_URL_MISSING` and no finding other than the known `ICON_MISSING` — e9c877d
#### Manual
- [ ] 1.5 The `Privacy` link in the README opens the published policy page
