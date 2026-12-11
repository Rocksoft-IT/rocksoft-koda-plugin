---
project: rocksoft-koda
context_type: brownfield
created: 2026-11-12
updated: 2026-12-08
source: detected-from-cwd
---

# Rocksoft Koda Plugin — Tech Stack

## Languages & Runtimes
- TypeScript/TSX for the Claude Code hooks module that hides the `rs-result`
  JSON block wherever a surface draws (terminal, desktop app, editor)
  (`hooks/hooks.json`, `hooks/register.tsx`, `types/index.d.ts`,
  `tests/register.test.tsx`); it runs inside Claude Code, so there is no
  compile step, package manager or lockfile. Codex ignores the module.
- Everything else is Markdown skill definitions (`skills/rs-feature/SKILL.md`)
  plus JSON configuration (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`,
  `.mcp.json`).
- Python 3, standard library only, for the routing hook scripts under `hooks/`
  (`hooks/scripts/koda_hook.py`) and their tests (`hooks/tests`), and for the
  OpenAI package build under `scripts/` (`scripts/build_openai_package.py`) and
  its tests (`scripts/tests`). No dependencies and no network modules;
  `python3` on the developer's machine is the only requirement.

## Integrations
- MCP server: Rocksoft Flow, configured in `.mcp.json` (`mcpServers.rocksoft-koda`),
  an HTTP MCP endpoint the `rs-feature` skill calls per `docs/flow-contract.md`.
  The same `.mcp.json` serves Claude and Codex (the Codex manifest points to it).

## CI/CD
- None detected (no `.github/workflows/`, `.gitlab-ci.yml`, or equivalent).

## Issue Tracker
- GitHub Issues (default) — `origin` is `github.com/Rocksoft-IT/rocksoft-koda-plugin`.

## Commands
- `claude plugin validate .` — checks the manifests and the module wiring.
- `claude plugin test .` — runs `tests/*.test.tsx` with the `claude-code/testing` kit.
- Test (hook scripts): `python3 -m unittest discover -s hooks/tests` (stdlib
  `unittest`; a single class, e.g. `-k PromptTests`).
- Build the OpenAI Plugin Directory package: `scripts/build-openai-package.sh`
  (writes `dist/rocksoft-koda-openai-<version>.zip`; needs `assets/logo.png` and
  `assets/icon.png`; validates the sources and the ZIP, stdlib `python3` only).
- Test (build script): `python3 -m unittest discover -s scripts/tests`.
- No install step; manifest and Markdown changes are reviewed by reading the
  diff.

## Tooling
- The plugin/marketplace manifests: Claude
  (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`) and Codex
  (`.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`). Both
  plugin manifests carry the same version. The Claude manifest also carries
  `"types": "./types/index.d.ts"` for the module's state contract.

## Open Stack Questions
(none — every axis here is either detected or genuinely not applicable to a
plugin of Markdown skills, JSON config and one hooks module)
