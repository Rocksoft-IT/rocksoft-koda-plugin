---
change_id: plugin-directory-validation
title: Plugin passes the Anthropic plugin directory validation
status: archived
created: 2026-12-08
updated: 2026-12-08
archived_at: 2026-12-08T08:32:56Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/28

<!-- rs-feature · track: quick · client: piotr@rocksoft.pl · repository: Rocksoft Koda Plugin -->

## Summary

We want to submit the rocksoft-koda plugin to the Anthropic plugin directory. Today the directory validator refuses it (no licence) and reports several warnings. Make the plugin pass `claude plugin validate --profile directory --strict .` cleanly.

## Problem & context

- **Current system:** `claude plugin validate --profile directory --strict .` (Claude Code 2.1.333) fails with:
  - ✘ `LICENSE_MISSING`: no LICENSE file and no `license` in `.claude-plugin/plugin.json`. The directory refuses the submission.
  - ⚠ `PRIVACY_URL_MISSING`: the plugin connects to a remote MCP server (`mcp.rocksoft.pl`) but declares no `privacyPolicyUrl`.
  - ⚠ `ICON_MISSING`: no icon (handled separately, see Out of scope).
  - ⚠ marketplace manifest: `.claude-plugin/marketplace.json` has no `description`.
  - ⚠ `types ./types/index.d.ts declares on $: nothing (no EngineInterface member)`.

## Scope

### In scope

1. Add a `LICENSE` file at the repo root with the MIT licence text, copyright Rocksoft. Set `"license": "MIT"` in `.claude-plugin/plugin.json`, and in `.codex-plugin/plugin.json` if its schema accepts the field.
2. Set `"privacyPolicyUrl": "https://rocksoft.pl/privacy"` in `.claude-plugin/plugin.json` and add a "Privacy" link to the same URL in `README.md`.
3. Add a top-level `description` to `.claude-plugin/marketplace.json`.
4. Resolve the `types/index.d.ts` warning so strict validation passes, without changing the hooks module's behaviour.
5. Bump the plugin version to 0.8.2 in every manifest that carries it.
6. In the PR description, note that the local validator does not apply the directory's rules for hooks modules (`hooks/register.tsx`). The developer portal's validation still has to confirm those.

### Out of scope (non-goals)

- Plugin icon: the image file will be supplied by the client and added separately. `ICON_MISSING` may remain the only warning after this change.
- Writing the privacy policy page itself.
- Any change to skills, the MCP server configuration or the rs-result hiding behaviour.

## Acceptance criteria

### AC-01: Directory profile passes

- **Given** the branch with this change
- **When** `claude plugin validate --profile directory .` runs
- **Then** it exits with code 0 and reports no problem the directory refuses a submission for

### AC-02: Strict validation is clean apart from the icon

- **Given** the branch with this change
- **When** `claude plugin validate --profile directory --strict .` runs
- **Then** the only remaining finding is `ICON_MISSING` (or none, if the icon was already added)

### AC-03: Existing behaviour preserved

- **Given** the plugin installed from this branch
- **When** the existing tests in `tests/register.test.tsx` run and a session uses rs-feature
- **Then** the tests pass and rs-result blocks are hidden exactly as in 0.8.1

## Constraints & preserved behavior

- `.mcp.json`, the skills and the hooks module keep working unchanged in Claude and Codex.

## Open questions

- The page https://rocksoft.pl/privacy must exist before the submission. Otherwise the directory review may flag a dead link.

## Metadata

- **Client:** piotr@rocksoft.pl
- **Repository:** Rocksoft Koda Plugin (git@github.com:Rocksoft-IT/rocksoft-koda-plugin.git)
- **Track:** quick
- **Created with:** rocksoft-koda rs-feature 0.8.1

---
<!-- rs-feature:meta -->
- client: piotr@rocksoft.pl
- requested-by: piotr@rocksoft.pl
- track: quick
- plugin: rocksoft-koda/rs-feature 0.8.1
- created: 2026-12-08T08:29:32.429Z

