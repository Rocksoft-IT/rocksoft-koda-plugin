# Point OpenAI listing links to existing pages — As-built Plan
<!-- AS-BUILT: reconstructed from PR/diff; not a forward plan -->

## Overview
**Path**: fast
Change two listing URLs in `.codex-plugin/plugin.json`, update `docs/openai-submission.md`, bump version to 0.10.3 in both manifests, README and USAGE.

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Listing links and 0.10.3 | 1 | — | yes | in-progress | 36 |

## Phase 1: As-built
### Required changes
- **File**: `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `README.md`, `USAGE.md`, `docs/openai-submission.md`
- **Goal**: listing links resolve to live pages; version strings read 0.10.3

### Success criteria
#### Automated
- `scripts/tests` pass; `scripts/build-openai-package.sh` builds `rocksoft-koda-openai-0.10.3.zip`
