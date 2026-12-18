# Status answer lists local work — As-built Plan
<!-- AS-BUILT: reconstructed from PR/diff; not a forward plan -->

## Overview
**Path**: fast
Extend `skills/rs-status/references/status.md` with local work handling; bump version to 0.10.6 in both manifests, README and USAGE.

## Increments
| # | Name | Phases | Depends on | User-visible | Status | PR |
|---|---|---|---|---|---|---|
| 1 | Local work in status, 0.10.6 | 1 | — | yes | in-progress | 43 |

## Phase 1: As-built
### Required changes
- **File**: `skills/rs-status/references/status.md`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md`, `USAGE.md`
- **Goal**: local items shown marked as local in existing groups; read-only; unchanged answer without `local_work`

### Success criteria
- AC-01 Listed in matching group, marked local
- AC-02 Resume request explained, nothing resumed
- AC-03 No local work: answer unchanged, no heading or error

## What we're NOT doing
Merging, resuming or stopping local sessions, a separate local view.

## Progress
<!-- AS-BUILT: criteria left unchecked — rs-impl_review verifies them against the diff. -->

### Phase 1: As-built
#### Automated
- [ ] 1.1 Manifests, README and USAGE read 0.10.6
#### Manual
- [ ] 1.2 AC-01..AC-03 hold
