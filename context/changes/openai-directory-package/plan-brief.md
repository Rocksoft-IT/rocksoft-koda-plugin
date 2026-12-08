# OpenAI directory package — Plan Brief
Full plan: `context/changes/openai-directory-package/plan.md` · issue text: `change.md` (issue #32)

## What & why
Rocksoft wants to submit Koda to the OpenAI Plugin Directory (ChatGPT and Codex). OpenAI validates a ZIP: complete listing metadata, explicit OAuth settings, review test cases, and no lifecycle hooks. The repository must produce that ZIP while Claude and Codex installs from the repository stay exactly as they are.

## Starting point
The Codex manifest has no listing URLs, icons or review data; `.mcp.json` is a bare HTTP entry; `hooks/` exists and OpenAI rejects hooks; no build step exists. OpenAI's docs were read in full for the manifest shape and the ZIP error catalogue. Both clients were checked in scratch copies (Claude 2.1.337, codex-cli 0.174.0): they tolerate the OpenAI keys, and the Claude directory validator still reports only `ICON_MISSING`.

## Desired end state
`scripts/build-openai-package.sh` builds `dist/rocksoft-koda-openai-0.10.1.zip` (plugin root at the archive root, no hooks, OAuth block present) once the client adds `assets/logo.png` and `assets/icon.png`, and until then stops naming what is missing. `docs/openai-submission.md` explains the process. Everything else installed from the repository is unchanged except the version number.

## Complexity
MEDIUM — one increment and four phases, but a new build script with many validation rules, an auth-configuration decision, and behaviour defined by external docs that cannot be exercised end to end here (the portal, the icon). Research and framing skipped: the issue is spec-complete and every claim was checked directly against the OpenAI docs and the installed clients (Jev dry mode returned `unavailable`).

## Key decisions made
| Decision | Choice | Why | Source |
|---|---|---|---|
| Areas | One area, A1 openai-package, one increment | All work is one distribution surface | Orchestrator |
| Path | Full chain, not fast path | Touches OAuth config and adds a build script | Orchestrator |
| Research / framing | Both skipped | See Complexity; Jev `unavailable` (dry mode) | Auto |
| Where the OAuth block lives | Only in the generated package's `.mcp.json`, injected from `scripts/openai-mcp-auth.json`; repository `.mcp.json` byte-identical | Both clients accept the unknown key (`claude mcp get`, `codex mcp list`/`plugin add`), but neither was shown to ignore `baseScopes` and fixed endpoints at sign-in, and AC-03 forbids any sign-in change; the issue allows the package-only route | Consult (advisor, HIGH confidence) |
| Where review and publication blocks live | In the repository `.codex-plugin/plugin.json` under `extensions["com.openai"]` | OpenAI reads them from this file for Codex-format packages; they are inert metadata, `codex plugin add` installed a manifest with them | Auto |
| ZIP layout | Plugin root at the archive root, files only | OpenAI accepts root or one top-level directory without siblings; archive root is the documented example | Auto |
| Build language | `python3` stdlib behind `scripts/build-openai-package.sh` | No `zip` or `jq` on the machine; JSON and PNG/SVG header checks needed; stdlib Python is already the repo's script runtime | Auto |
| Image formats in the script | `.png` and `.svg` checked fully; JPEG/WebP rejected with a message | The issue names `./assets/logo.png` and `icon.png`; avoids unverified parsers | Auto |
| Failure behaviour | Collect all problems, print them all, exit 1, write no ZIP; post-build re-check of the ZIP | AC-04 wants a message naming what is missing; the re-check makes `hooks/` leakage impossible by any route | Issue |
| Version | `0.10.1` in both manifests, README, USAGE | Metadata only, no behaviour change; same as the `plugin-directory-validation` precedent (patch bump); `minKodaVersion` examples are unrelated and stay | Auto |
| `demo_recording_url` | `example.com` placeholder; the build warns but does not fail | Issue: stays a placeholder until the walkthrough is recorded | Issue |
| `brandColor`, `countries`, translations, onboarding skill | Omitted | Issue: optional or undecided; brand colour unknown | Issue |
| Tool names in review cases | Taken from the issue, unverified against the server | Draft in the issue; only `send_feedback` and the `rs-feature` tools appear in this repo | Issue |
| User-visible | `yes` | The package touches auth settings and external listing metadata; a human should look at the PR | Auto |

## Scope
In: Codex manifest metadata, build script and OAuth data file, unit tests, tech-stack commands, submission guide, README pointer, version bump. Out: icon, terms and support pages, tool annotations, reviewer account, domain token, countries, any skill, hooks or Claude manifest change other than the version.

## Increments at a glance
| # | Delivers | Depends on | User-visible | Key risk |
|---|---|---|---|---|
| 1 | Manifest metadata, build script with tests, docs, 0.10.1 | — | yes | OpenAI portal rules not exercisable locally |

## Phases at a glance
| Phase | Increment | Delivers | Key risk |
|---|---|---|---|
| 1 | 1 | Codex manifest fields, review/publication blocks, version | Claude directory result must stay `ICON_MISSING` only |
| 2 | 1 | Build script, OAuth data file, `.gitignore` | Rule list drifting from the portal's |
| 3 | 1 | Unit tests on a generated fixture, stack Commands | Fixture must not hide a missing real input |
| 4 | 1 | `docs/openai-submission.md`, README pointer | None |

## Open risks & assumptions
- decision-to-verify: the repository `.mcp.json` is not the shipped one; if OpenAI requires the submitted package to equal the public repository, the block would have to move into `.mcp.json` after a sign-in check in both clients.
- The portal's own validation is the final judge; the script mirrors the documented rules only. The first real upload may report findings the script cannot know.
- The build fails until `assets/logo.png` and `assets/icon.png` exist, the terms and support pages must be live before submission, and the demo recording URL is a placeholder (all from the issue).
- Tool names in the draft test cases must be checked against the MCP server before submission.

## Success criteria (summary)
Manifest fields, limits and version checked by script; Claude directory validation, `claude plugin test .` (12) and hook tests (61) unchanged; build script tests pass; the real repository build fails naming both missing images; docs cover hooks, credentials, domain challenge and data residency.
