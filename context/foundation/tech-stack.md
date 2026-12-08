---
project: rocksoft-koda
context_type: brownfield
created: 2026-11-12
updated: 2026-12-01
source: detected-from-cwd
---

# Rocksoft Koda Plugin — Tech Stack

## Languages & Runtimes
- TypeScript/TSX for the Claude Code hooks module that hides the `rs-result`
  JSON block wherever a surface draws (terminal, desktop app, editor) (`hooks/hooks.json`, `hooks/register.tsx`,
  `types/index.d.ts`, `tests/register.test.tsx`); it runs inside Claude Code,
  so there is no compile step, package manager or lockfile. Everything else is
  Markdown skill definitions (`skills/rs-feature/SKILL.md`) and JSON
  configuration (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`,
  `.mcp.json`). Codex ignores the module.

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
- No install/build commands apply; skill and manifest changes are reviewed by
  reading the Markdown/JSON diff.

## Tooling
- The plugin/marketplace manifests: Claude
  (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`) and Codex
  (`.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`). Both
  plugin manifests carry the same version. The Claude manifest also carries
  `"types": "./types/index.d.ts"` for the module's state contract.

## Open Stack Questions
(none — every axis here is either detected or genuinely not applicable to a
plugin of Markdown skills, JSON config and one hooks module)
