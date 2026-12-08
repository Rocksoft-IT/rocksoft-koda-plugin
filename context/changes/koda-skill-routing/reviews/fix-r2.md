# Fix round 2 (increment 1, feedback cycle 1)

Report: reviews/impl-review-inc-1-feedback-1.md. Findings fixed: F4. F2 and F3 are ACCEPT, untouched (F3 items 2-3 and pr-summary wording now read `0.9.0` when propagated into increment 2).

## F4: version bump 0.8.3 -> 0.9.0
Edited `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:131`, `USAGE.md:196`. Minor bump (new capability: rs-skills dependency and marketplaces) above main's `0.8.3`, so installed copies see a new version. plan.md left as is (frozen outside Progress); row 1.2 is read as "both manifests, README and USAGE say the same version", now `0.9.0`.

## Verification (documentation/JSON only, no test suite, no build)
- 1.1 `python3 -c "import json; json.load(open(f))"` for the four JSON files: all printed `ok`.
- 1.2 `grep -n '"version"' .claude-plugin/plugin.json .codex-plugin/plugin.json` -> both `"version": "0.9.0"`; `grep -n '0\.9\.0' README.md USAGE.md` -> `README.md:131`, `USAGE.md:196`; `grep -rn '0\.8\.3' . --exclude-dir=.git --exclude-dir=context --exclude-dir=.worktrees` -> no output.
- 1.5 `git diff --quiet 336d83f -- skills .mcp.json docs/flow-contract.md` -> exit 0 (`preserved`).
- Red-first proof: not applicable (no tests changed). Full suite and baseline: none exist. Build: none.
