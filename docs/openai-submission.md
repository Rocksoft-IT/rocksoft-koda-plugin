# Submitting Rocksoft Koda to the OpenAI Plugin Directory

One submission covers ChatGPT and Codex (CLI, IDE extension, Codex cloud). The
portal takes a ZIP package. This page explains how to build it from this
repository and what to do around it. Installs from this repository (Claude
and Codex) are not affected by anything described here.

## What the package contains

The ZIP has one plugin root at the archive root with exactly:

- `.codex-plugin/plugin.json` (verbatim from the repository; it carries the
  listing links, the review test cases and the release notes)
- `.mcp.json` (the repository file plus the OpenAI OAuth block, see below)
- `skills/`
- `assets/` (`logo.png`, `icon.png`)
- `LICENSE` and `README.md`

It leaves out `hooks/`, `tests/`, `types/`, `context/`, `docs/`,
`.claude-plugin/`, `.agents/` and `dist/`.

The hooks stay out because OpenAI states that plugin ZIPs containing lifecycle
hooks "cannot currently be submitted". The hooks (routing hints, Koda doctor,
`rs-result` hiding) only matter in local Claude Code and Codex sessions
installed from this repository, which keep them.

## Prerequisites

Before the build can succeed:

1. `assets/logo.png` and `assets/icon.png` exist: square, PNG or SVG, at least
   48 x 48 px (at most 4096), at most 5 MiB each. The manifest points to them
   as `./assets/logo.png` and `./assets/icon.png`.
2. The pages behind the listing links are live. Terms of service point to the
   Rocksoft Koda privacy policy (`https://rocksoft.pl/koda/privacy-policy/`)
   and support points to the contact form (`https://rocksoft.pl/contact/`).
3. `extensions["com.openai"].review.demo_recording_url` in
   `.codex-plugin/plugin.json` points to the walkthrough recording
   (https://youtu.be/GxsBK-PRRnI). The build warns if it is ever reset to a
   placeholder on `example.com`.
4. Decide `extensions["com.openai"].publication.countries`. It is omitted
   today, so OpenAI's default targeting applies.
5. The review test cases name tools that come from the issue draft; check
   them against the MCP server's real tool names before submitting.

## How to build

```
scripts/build-openai-package.sh
```

Only `python3` (standard library) is needed; there is no `zip` or `jq`
dependency. The package is written to
`dist/rocksoft-koda-openai-<version>.zip` (`dist/` is git-ignored). Options:
`--root <dir>` (the repository, default: the one holding the script) and
`--out-dir <dir>`.

When something is wrong, the script writes nothing and prints every problem at
once, for example:

```
build-openai-package: 2 problem(s):
- assets/logo.png (interface.logo) is missing
- assets/icon.png (interface.composerIcon) is missing
```

It checks the manifests (valid JSON, equal versions, required `interface`
fields, the documented text and URL limits, exactly 5 positive and 3 negative
test cases, no `hooks` key, no reviewer credentials), the icons (exist, square,
size, real PNG or SVG), the skills tree (no symlinks, a `SKILL.md` per skill)
and the OAuth data file. After writing the ZIP it opens it again and checks
the member list, the excluded directories (no `hooks` path anywhere), the
entry, depth and size limits, and the packaged JSON. A ZIP that fails this
second check is deleted.

Tests for the script: `python3 -m unittest discover -s scripts/tests`.

## The OAuth block

OpenAI wants a public submission to declare OAuth explicitly, under
`extensions["com.openai"].auth` on the server entry of `.mcp.json`. The build
injects it from `scripts/openai-mcp-auth.json` into the packaged `.mcp.json`
only. The repository's `.mcp.json` stays as it is: neither Claude Code nor
Codex rejects the key, but whether they act on it at sign-in was not verified,
and installs from the repository must keep signing in exactly as before. The
values come from `https://mcp.rocksoft.pl/.well-known/oauth-authorization-server`
(dynamic client registration, no client secret). If the server's metadata
changes, edit the data file and rebuild.

## Reviewer access and the domain challenge

- Reviewer credentials for the test account go only in the OpenAI dashboard
  under "Review details", never in the ZIP or in this repository. The portal
  rejects `test_credentials` and `reviewer_instructions` inside the package,
  and the build refuses them too.
- Domain verification: serve the challenge token as plain text (the exact
  token, no JSON, no extra whitespace) at
  `https://mcp.rocksoft.pl/.well-known/openai-apps-challenge`. This is server
  work outside this repository.
- The publishing project in the OpenAI dashboard must use global (not EU)
  data residency.
- MCP tool annotations (`readOnlyHint`, `destructiveHint`, `openWorldHint`)
  live on the MCP server, not here.

## Version bump rule

Both manifests carry the same version, and the build fails if they differ.
For a new release change it in `.claude-plugin/plugin.json`,
`.codex-plugin/plugin.json`, `README.md` (`## Wersja`) and `USAGE.md` (the
closing line), update `publication.release_notes`, then rebuild.

## OpenAI documentation

- https://developers.openai.com/plugins/deploy/submission
- https://developers.openai.com/plugins/deploy/submission-errors
- https://developers.openai.com/plugins/guides/submit-claude-plugin
- https://developers.openai.com/codex/plugins/build
