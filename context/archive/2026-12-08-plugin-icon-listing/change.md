---
change_id: plugin-icon-listing
title: Plugin ships an icon for the Claude plugin directory listing
status: archived
created: 2026-12-08
updated: 2026-12-08
archived_at: 2026-12-08T13:47:51Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/33

## Summary

Add the Rocksoft icon to the rocksoft-koda plugin so the Claude plugin directory shows it on the listing and the directory validator no longer reports `ICON_MISSING`.

## Problem & context

- **Current system:** `claude plugin validate --profile directory --strict .` on `main` (1fd4014) reports exactly one finding: `ICON_MISSING` (warning) — no `icon` in `.claude-plugin/plugin.json` and no file at `.claude-plugin/icon.png`.
- The validator's own fix text: a square PNG or JPEG, 512–2048 px per side, under 2 MB; SVG and WebP are not accepted. The icon may become the listing icon only the first time the plugin is saved or submitted in the developer portal.
- The client supplied the icon: a 512×512 PNG, 27 476 bytes. It is already committed on the branch `assets/koda-icon` (commit `e97ac77`) at `.claude-plugin/icon.png` (see Icon source).

## Scope

### In scope

1. Take `.claude-plugin/icon.png` from the branch `assets/koda-icon` (for example `git fetch origin assets/koda-icon && git checkout origin/assets/koda-icon -- .claude-plugin/icon.png`). Its SHA-256 must be `7d9bde9956c24f5e84e6e3d987ebd375b6b5c511029b4255a172648db9439186` and its size 27 476 bytes. Do not re-encode, resize or optimise the image.
2. Set `"icon": "./.claude-plugin/icon.png"` (or the path form the manifest schema expects) in `.claude-plugin/plugin.json`.
3. Bump the plugin version 0.10.0 → 0.10.1 in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `README.md` and `USAGE.md`. Leave `minKodaVersion` in `docs/agents-md-section.md` unchanged (it is a minimum, not the current version).

### Out of scope (non-goals)

- A Codex icon/logo in `.codex-plugin/plugin.json`.
- Anything blocked only by the "Verified organization" rules (command hooks, the hooks module, `allowed-tools`, non-Markdown files) — handled separately through organization verification.
- Any change to skills, hooks, `.mcp.json` or behaviour.
- Merging or deleting the `assets/koda-icon` branch; it is only the file source.

## Acceptance criteria

### AC-01: Icon file is byte-identical to the client's
- **Given** the branch with this change
- **When** `sha256sum .claude-plugin/icon.png` runs
- **Then** it prints `7d9bde9956c24f5e84e6e3d987ebd375b6b5c511029b4255a172648db9439186` and the file is a 512×512 PNG

### AC-02: Directory validator reports no icon finding
- **Given** the branch with this change
- **When** `claude plugin validate --profile directory --strict --json .` runs
- **Then** `directory.findings` contains no `ICON_MISSING` (and, on the current main, is empty)

### AC-03: Version bumped consistently
- **Given** the branch with this change
- **When** the repo is searched for `0.10.0`
- **Then** only `docs/agents-md-section.md` (`minKodaVersion`) and archived `context/` files still contain it; both manifests, README and USAGE say `0.10.1`

### AC-04: Behaviour preserved
- **Given** the branch with this change
- **When** the existing tests run (`claude plugin test .`, `python3 -m unittest discover -s hooks/tests`)
- **Then** they pass unchanged

## Constraints & preserved behavior

- The PNG must be committed as a binary file (no line-ending conversion); add a `.gitattributes` entry such as `*.png binary` if needed.

## Icon source

- Branch `assets/koda-icon`, commit `e97ac77`, file `.claude-plugin/icon.png` — 512×512 PNG, 27 476 bytes, SHA-256 `7d9bde9956c24f5e84e6e3d987ebd375b6b5c511029b4255a172648db9439186`.

## Open questions

- The plugin is already saved in the developer portal; per the validator the icon may not replace the listing icon after the first save. The client will check in the portal whether the icon can be set there.

## Metadata

- **Client:** piotr@rocksoft.pl
- **Repository:** Rocksoft Koda Plugin (git@github.com:Rocksoft-IT/rocksoft-koda-plugin.git)
- **Track:** quick

---
<!-- rs-feature:meta -->
- client: piotr@rocksoft.pl
- requested-by: piotr@rocksoft.pl
- track: quick
- plugin: rocksoft-koda/rs-feature unknown
- created: 2026-12-08T13:45:33.496Z
