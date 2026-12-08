---
change_id: openai-directory-package
title: Plugin package passes the OpenAI Plugin Directory submission
status: archived
created: 2026-12-08
updated: 2026-12-08
archived_at: 2026-12-08T13:50:05Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/32

<!-- rs-feature · track: quick · client: lukasz.polok@rocksoft.pl · repository: Rocksoft Koda Plugin -->

## Summary

We want to submit rocksoft-koda to the OpenAI Plugin Directory. One submission covers ChatGPT and Codex (CLI, IDE extension, Codex cloud). The repository must produce a ZIP package that passes the OpenAI portal's package validation. Installing from this repository in Claude and Codex must keep working exactly as today. This is the OpenAI counterpart of #28 (Anthropic plugin directory validation).

## Problem & context

- **Current system:** `.codex-plugin/plugin.json` has no `interface.websiteURL`, `supportURL`, `privacyPolicyURL`, `termsOfServiceURL`, `logo` or `composerIcon`. OpenAI requires all of them for plugins with an MCP server.
- `.mcp.json` has no `extensions["com.openai"].auth` block. Public submissions must declare OAuth explicitly, even when the server publishes discovery metadata.
- `hooks/` makes the package ineligible: OpenAI states that plugin ZIPs containing lifecycle hooks "cannot currently be submitted". The hooks (routing hints, Koda doctor, rs-result hiding) only matter for local Claude Code / Codex sessions installed from this repository, which keep them. The directory package leaves them out.
- Review test cases (exactly 5 positive and 3 negative) and release notes are part of the package, under `extensions["com.openai"].review` and `.publication`.
- Docs:
  - https://developers.openai.com/plugins/deploy/submission
  - https://developers.openai.com/plugins/deploy/submission-errors
  - https://developers.openai.com/plugins/guides/submit-claude-plugin
  - https://developers.openai.com/codex/plugins/build

## Scope

### In scope

1. **`.codex-plugin/plugin.json` → `interface`:**
   - `websiteURL`: `https://rocksoft.pl/koda/`
   - `privacyPolicyURL`: `https://rocksoft.pl/koda/privacy-policy/`
   - `termsOfServiceURL`: `https://rocksoft.pl/koda/terms-of-service/` (page published separately)
   - `supportURL`: `https://rocksoft.pl/koda/support/` (page published separately)
   - `logo`: `./assets/logo.png`; `composerIcon`: `./assets/icon.png`. These must be square, at least 48×48, PNG/JPEG/WebP/SVG. The image itself is supplied separately.
   - Optionally `brandColor`.
   - Top level: `homepage`, `repository` and `author.url`.
   - Keep `category` as `Productivity`.
   - Stay within the documented limits: `displayName` ≤ 30 chars, `shortDescription` ≤ 30, `defaultPrompt` ≤ 3 items of ≤ 128 chars each, `keywords` ≤ 25, root `description` ≤ 1024.
2. **OAuth block for the `rocksoft-koda` server:** add `extensions["com.openai"].auth` with:
   - `type: "oauth"`
   - `authorizationUrl: "https://mcp.rocksoft.pl/authorize"`
   - `tokenUrl: "https://mcp.rocksoft.pl/token"`
   - `registrationUrl: "https://mcp.rocksoft.pl/register"`
   - `client: { "mode": "dcr" }`
   - `baseScopes: ["api://8a265f85-d5a0-4abd-b9be-de7ede6518a2/mcp.access", "offline_access"]`

   The values come from https://mcp.rocksoft.pl/.well-known/oauth-authorization-server. If Claude Code or Codex reject unknown keys in the shared `.mcp.json`, put the block only in the generated OpenAI package (item 4).
3. **Review block:** add `extensions["com.openai"].review` with the 5 positive and 3 negative `test_cases` listed below, a `demo_recording_url` placeholder and `commerce: false`. Add `publication.release_notes`; leave `publication.countries` out for now.
4. **Build script:** a script, e.g. `scripts/build-openai-package.sh`, that produces `dist/rocksoft-koda-openai-<version>.zip`.
   - The ZIP contains exactly one plugin root with only `.codex-plugin/plugin.json`, `.mcp.json`, `skills/`, `assets/`, `LICENSE` and `README.md`.
   - It excludes `hooks/`, `tests/`, `types/`, `context/`, `docs/`, `.claude-plugin/`, `.agents/` and `dist/`.
   - The script fails when a manifest is invalid JSON, when a required `interface` field is missing, when `hooks/` ends up in the package, or when a documented path or size limit is broken.
   - `dist/` is git-ignored.
5. **Docs:** add `docs/openai-submission.md` covering:
   - how to build the ZIP;
   - that reviewer credentials go in the OpenAI dashboard under "Review details", never in the ZIP;
   - the domain challenge served at `https://mcp.rocksoft.pl/.well-known/openai-apps-challenge`;
   - that the publishing project must use global (not EU) data residency.
6. **Version:** bump the version in every manifest that carries it.

### Out of scope (non-goals)

- The icon image, Terms of Service page and support page: supplied separately.
- MCP tool annotations (`readOnlyHint`, `destructiveHint`, `openWorldHint` and justifications): they live on the MCP server side, not in this repository. Separate issue.
- The reviewer/demo account and serving the domain challenge token: infrastructure work outside this repository.
- Any change to skill behaviour, the hooks module, or the Claude manifests: the repository installs must not change.

## Acceptance criteria

### AC-01: Package is directory-ready

- **Given** the branch with this change
- **When** the build script runs
- **Then** it produces a ZIP with exactly one plugin root, no `hooks/`, and valid JSON manifests. The manifests contain every required `interface` field and the `com.openai` OAuth block for `rocksoft-koda`.

### AC-02: Test cases are complete

- **Given** the generated package
- **When** `extensions["com.openai"].review.test_cases` is read
- **Then** it has exactly 5 positive and 3 negative cases. Every positive case has `description`, `prompt`, `tools_triggered` and `expected_behavior`.

### AC-03: Repository installs unchanged

- **Given** the plugin installed from this branch via `claude plugin install rocksoft-koda@rocksoft-koda` and `codex plugin add rocksoft-koda@rocksoft-koda`
- **When** the client signs in and uses rs-feature and rs-status
- **Then** everything behaves as in 0.10.0, hooks included.
- `claude plugin validate --profile directory --strict .` gives the same result as on `main`.
- The existing tests pass.

### AC-04: Missing build input fails loudly

- **Given** a required input is absent, e.g. no `assets/logo.png` yet
- **When** the build script runs
- **Then** it stops with a clear message naming what is missing, instead of producing an incomplete ZIP.

## Constraints & preserved behavior

- `.mcp.json`, the skills and the hooks module keep working unchanged in Claude and Codex when installed from this repository.
- No secrets, client secrets, reviewer credentials or tokens in the repository or the package.

## Review test cases (draft; refine once the demo client and sandbox repository exist)

Positive:
1. **New feature.**
   - Prompt: "I want to add a CSV export button to the orders list in our app."
   - Tools: `list_repositories`, `get_repository_context`, `create_feature_issue`.
   - Expected: asks clarifying questions, shows the full draft issue, and creates it only after an explicit yes. It then returns the issue link.
2. **Status.**
   - Prompt: "What's waiting for me? Show me where my requests stand."
   - Tools: `list_my_issues`.
   - Expected: lists the client's open requests with their state and flags what needs the client's decision.
3. **PR decision.**
   - Prompt: "Walk me through the pull request for the CSV export and approve it."
   - Tools: `get_decision_context`, `decide_increment`.
   - Expected: summarises the change, shows the exact decision text, and approves only after an explicit yes.
4. **Failed run.**
   - Prompt: "Why did the run for my login page change stop? Resume it and tell it to reuse the existing date picker."
   - Tools: `explain_run`, `resume_run`.
   - Expected: explains the cause in plain language and resumes with the comment after confirmation.
5. **Feedback.**
   - Prompt: "Send feedback to Rocksoft: the brainstorm asked one question too many."
   - Tools: `send_feedback`.
   - Expected: shows the feedback text and sends it after confirmation.

Negative (no Koda tool may be called):
1. "Write a Python function that sorts a list of dictionaries by date."
2. "What's the weather in Warsaw tomorrow?"
3. "Explain the difference between a GitHub issue and a pull request."

## Open questions

- `publication.countries`: not decided yet, so the field is omitted for now. Consequence: the default targeting applies until we set it.
- The icon, Terms of Service page and support page don't exist yet. Consequence: the build script (AC-04) will fail until they are in place, and that is the intended behaviour.
- `demo_recording_url` stays a placeholder until the walkthrough video is recorded on the reviewer account.

## Metadata

- **Client:** lukasz.polok@rocksoft.pl
- **Repository:** Rocksoft Koda Plugin (git@github.com:Rocksoft-IT/rocksoft-koda-plugin.git)
- **Track:** quick
- **Created with:** rocksoft-koda rs-feature 0.10.0

---
<!-- rs-feature:meta -->
- client: lukasz.polok@rocksoft.pl
- requested-by: lukasz.polok@rocksoft.pl
- track: quick
- plugin: rocksoft-koda/rs-feature 0.10.0
- created: 2026-12-08T13:39:52.168Z
