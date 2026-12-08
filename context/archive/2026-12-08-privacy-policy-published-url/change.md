---
change_id: privacy-policy-published-url
title: Plugin points to the published Rocksoft Koda privacy policy
status: archived
created: 2026-12-08
updated: 2026-12-08
archived_at: 2026-12-08T08:57:51Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/30

<!-- rs-feature · track: quick · client: piotr@rocksoft.pl · repository: Rocksoft Koda Plugin -->

## Summary

The Rocksoft Koda privacy policy is now published at https://rocksoft.pl/koda/privacy-policy/. The plugin still declares the placeholder https://rocksoft.pl/privacy, which does not exist. Point the plugin's privacy links to the published page so the plugin directory review and users land on the real policy.

## Problem & context

- **Current system:** `.claude-plugin/plugin.json` has `"privacyPolicyUrl": "https://rocksoft.pl/privacy"` and `README.md` (section `## Prywatność`) links `[Privacy](https://rocksoft.pl/privacy)`. Both were added in #28/#29 with the note that the page must exist before directory submission.

## Scope

### In scope

1. `privacyPolicyUrl` in `.claude-plugin/plugin.json` becomes `https://rocksoft.pl/koda/privacy-policy/`.
2. The `Privacy` link in `README.md` points to the same URL.
3. No other reference to `https://rocksoft.pl/privacy` remains in manifests or docs (archived `context/` records stay as they are).

### Out of scope (non-goals)

- Changing the policy text — it is managed in Bee CMS.
- Adding a Codex `privacyPolicyURL` — not requested.

## Acceptance criteria

### AC-01: Manifest declares the published policy

- **Given** the plugin repository
- **When** `.claude-plugin/plugin.json` is read
- **Then** `privacyPolicyUrl` is `https://rocksoft.pl/koda/privacy-policy/` and the file is valid JSON

### AC-02: README links the same page

- **Given** `README.md`
- **When** the `## Prywatność` section is read
- **Then** its `Privacy` link targets `https://rocksoft.pl/koda/privacy-policy/` and no manifest or doc outside `context/` still contains `https://rocksoft.pl/privacy)` or `"https://rocksoft.pl/privacy"`

### AC-03: Directory validation still passes

- **Given** the changed files
- **When** `claude plugin validate --profile directory --strict .` runs
- **Then** there is no `PRIVACY_URL_MISSING` and no new finding compared with 0.8.2 (the known icon finding may remain)

## Constraints & preserved behavior

- Skills, `.mcp.json` and `hooks/` do not change.

## Open questions

- Version bump (0.8.2 → 0.8.3) for a metadata-only change — builder follows the repo's versioning rule.

## Metadata

- **Client:** piotr@rocksoft.pl
- **Repository:** Rocksoft Koda Plugin (git@github.com:Rocksoft-IT/rocksoft-koda-plugin.git)
- **Track:** quick
- **Created with:** rocksoft-koda rs-feature 0.2.0

---
<!-- rs-feature:meta -->
- client: piotr@rocksoft.pl
- requested-by: piotr@rocksoft.pl
- track: quick
- plugin: rocksoft-koda/rs-feature 0.2.0
- created: 2026-12-08T08:55:56.422Z
