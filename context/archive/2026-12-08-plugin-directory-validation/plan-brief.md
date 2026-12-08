# Plugin directory validation — Plan Brief
Full plan: `context/changes/plugin-directory-validation/plan.md` · issue text: `change.md`

## Complexity
LOW — one increment, one phase, six small metadata edits; the only judgment call is the `types/index.d.ts` item. Skipped: rs-research (the issue is spec-complete and every claim was checked by running the validator, Jev dry-mode `unavailable`), rs-frame (the stated outcome is a validator result, not a cause; the one dubious claim was settled by `--json`).

## Key decisions made
| Decision | Choice | Why | Source |
|---|---|---|---|
| Areas | One area, A1 plugin-manifests, one increment | All items are packaging metadata for one plugin | Orchestrator |
| `types/index.d.ts` "warning" | Leave the file unchanged | `--json` shows it in `contents[0].notes`, not `directory.findings`; strict exit depends only on ICON_MISSING; touching types risks AC-03 | Auto |
| Validator as automated criterion | Use `claude plugin validate --profile directory [--strict --json] .` and `claude plugin test .` | `claude` 2.1.337 is installed; both commands ran locally | Auto |
| Strict exit code | Accept exit 1 under `--strict` (icon out of scope); assert findings == `["ICON_MISSING"]` | Issue AC-02 allows ICON_MISSING as the only remaining finding | Issue |
| Codex `license` | Add `"license": "MIT"` to `.codex-plugin/plugin.json` | Issue: "if its schema accepts the field"; Codex manifests have a top-level `license` | Auto |
| Codex privacy URL / marketplace `.agents` | Not added | Not requested; avoids widening the Codex contract | Auto |
| Privacy link in README | New `## Prywatność` section, link text `Privacy` | README is Polish; the validator looks for a "Privacy" link | Auto |
| Version | 0.8.2 in both manifests, README, USAGE | Issue item 5; grep found 0.8.1 only in those four places | Issue |
| Research / framing | Both skipped | See Complexity | Auto |

## Open risks & assumptions
- `https://rocksoft.pl/privacy` must exist before submission (issue open question); the PR description should repeat it.
- The local validator skips directory rules for hooks modules; the developer portal must confirm `hooks/register.tsx` (put in the PR description, Manual row 1.8).
- `ICON_MISSING` remains, so `--strict` still exits 1 until the client adds the icon.
