# Fix round 1 (increment 1, feedback cycle 1)

Report: reviews/impl-review-inc-1-feedback-1.md. Findings fixed: F1. F2 and F3 are ACCEPT, untouched.

## F1: version bump 0.7.0 -> 0.8.0
Edited `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3`, `README.md:119`, `USAGE.md:196`.

Adaptation against plan row 1.2: the plan names `0.7.0`, which main took for koda-post-issue-flows; the increment now ships `0.8.0` (minor bump, new capability). plan.md left as is (frozen outside Progress); row 1.2 is read as "both manifests, README and USAGE say the same version", now `0.8.0`.

## Verification (documentation/JSON only, no test suite, no build)
- Phase 1 criteria:
  - 1.1 `python3 -c "import json; json.load(open(f))"` for `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`: all four printed `ok`.
  - 1.2 `grep -n '"version"' .claude-plugin/plugin.json .codex-plugin/plugin.json` -> both `"version": "0.8.0"`; `grep -n '0\.8\.0' README.md USAGE.md` -> `README.md:119`, `USAGE.md:196`; `grep -rn '0\.7\.0' . --exclude-dir=.git --exclude-dir=context` -> no output.
  - 1.3 `dependencies` still present in `.claude-plugin/plugin.json:15` (marketplace files untouched by this fix).
  - 1.5 `git diff --quiet origin/main...HEAD -- skills .mcp.json docs/flow-contract.md` -> exit 0 (`preserved`).
- Phase 2 criteria: `docs/client-setup.md` exists; README links it (2 matches); neither file touched by this fix.
- Red-first proof: not applicable (no tests changed; documentation/JSON fix).
- Full suite and baseline: none exist in this repo for this increment. Build: none.
