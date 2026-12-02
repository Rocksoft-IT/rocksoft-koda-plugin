---
change_id: hide-rs-result-block
title: Hide the rs-result JSON block in local Claude Code sessions
status: archived
created: 2026-12-01
updated: 2026-12-01
archived_at: 2026-12-01T14:56:52Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/21

<!-- rs-feature · track: feature · client: piotr@rocksoft.pl · repository: Rocksoft Koda Plugin -->

## Summary

Clients and Rocksoft staff who run the rs-* skills in a local Claude Code session see a raw `json rs-result` block at the end of every skill reply. The block is needed by the next iteration and by server-side runs, not by the person reading the terminal. The `rocksoft-koda` plugin should hide it from the local transcript, as a display-only change, and leave everything stored, sent to the model, or produced by server runs exactly as it is.

## Problem & context

- **Who / when / cost:** people running rs-* skills in Claude Code (terminal or desktop app), after every skill step. The block is noise in the transcript and makes finished work look unfinished.
- **Current system:** `rocksoft-koda` 0.7.0 ships the skills `rs-feature` and `rs-status` and the `rocksoft-koda` MCP connector. It has no hooks and no code (`context/foundation/tech-stack.md`: Markdown and JSON only). The rs-skills contract (rs-core §2) ends every skill and agent reply with a fenced `json rs-result` block followed by a `Status:` line. A Stop hook in rs-skills requires the block and Cezar parses it, so the block itself must keep being produced.
- **Why this plugin:** client repositories may carry rs-skills as a plugin or as a repository bundle. The bundle turns the rs-skills plugin off (`"rs-skills@rocksoft": false`), so a mod placed in rs-skills would not reach bundle clients. `rocksoft-koda` is a separate plugin that stays on, so the mod lives here (decision: variant B, not a separate plugin).

## Scope

### In scope

1. Add a Claude Code hooks module to `rocksoft-koda` that rewrites only the text the local transcript draws for an assistant reply, removing the `json rs-result` block (details below).
2. Hide the block only in a session where a person is at the prompt (interactive, with a drawing surface). In `-p` runs and the SDK the module does nothing.
3. Keep the block visible when it is `blocked` or carries a non-empty `questions` (those are written for the client).
4. Provide `/rs-result` to show or hide the block (hidden by default).
5. Bump the version in both manifests (0.7.0 to 0.8.0), update the README (what it hides, local only, `/rs-result`) and `tech-stack.md` (the plugin now has code).
6. Before bumping versions, verify on a clean Claude Code install from the marketplace that the module loads and that the Koda skills and MCP still work (release gate).

### Out of scope (non-goals)

- Changing the rs-skills contract or its Stop hook — the block must keep being produced.
- Changing the repository bundle tooling (`build_bundle.py`, `update_client_repos.py`).
- Hiding anything other than the `rs-result` block.
- Support for the module in Codex; the Codex manifest and `.agents/plugins/marketplace.json` change only in version.
- Any change to what the model, Cezar or a `-p`/SDK run receives or prints.
- A separate marketplace plugin for the module (decided against).
- Changes to `cezar`, `N8N Hosting` or `RS MCP Gateway`.

## Requirements

- FR-001: A Koda client running Claude Code locally does not see the `json rs-result` block in the transcript; the reply text and the `Status:` line remain. Priority: must-have. Change: new
  > Challenge: hiding could leave the client unaware that something waits for them. Outcome: FR-002.
- FR-002: A block with status `blocked`, or with a non-empty `questions`, stays visible. Priority: must-have. Change: new
- FR-003: Ordinary JSON blocks that do not name an rs-* skill and a status stay visible. Priority: must-have. Change: new
- FR-004: The client can show or hide the block with `/rs-result` (hidden by default). Priority: must-have. Change: new
- FR-005: In a `-p` or SDK session the output is identical to today. Priority: must-have. Change: preserved
- FR-006: The stored message and what the model sees (Ctrl+O, the next iteration) are unchanged. Priority: must-have. Change: preserved
- FR-007: The skills `rs-feature`, `rs-status` and the MCP connector work as today, with no new sign-in steps. Priority: must-have. Change: preserved
- FR-008: The version is bumped in both manifests only after the marketplace-install verification passes. Priority: must-have. Change: new

## Acceptance criteria

### AC-01: The block is hidden locally

- **Given** a local interactive Claude Code session with `rocksoft-koda` installed from the marketplace
- **When** a skill reply ends with a `json rs-result` block (status `ready`, empty `questions`) followed by `Status: ready`
- **Then** the transcript shows the reply text and `Status: ready` but not the block

### AC-02: Blocks that need the client stay visible

- **Given** the same session
- **When** the block has status `blocked`, or `questions` is non-empty
- **Then** the block stays visible

### AC-03: Ordinary JSON is untouched

- **Given** the same session
- **When** a reply contains a fenced JSON block that does not name an rs-* skill and a status
- **Then** it is shown as written

### AC-04: Server runs are untouched

- **Given** a `claude -p` or SDK session with the plugin installed
- **When** a skill reply ends with the block
- **Then** the output contains the full block and `Status:` line, identical to a run without the plugin

### AC-05: Stored message and model are unchanged

- **Given** a reply whose block is hidden
- **When** the person opens the full message (Ctrl+O) or the next turn runs
- **Then** the stored message and what the model receives still contain the block

### AC-06: Release gate

- **Given** the change is ready but versions are not bumped
- **When** the plugin is installed from the marketplace on a clean Claude Code
- **Then** `/rs-result` exists, the block is hidden (AC-01), and `rs-feature`, `rs-status` and the MCP connector work; if any of this fails, stop and report instead of releasing

### AC-07: Toggle

- **Given** the block is hidden
- **When** the person runs `/rs-result` and then `/rs-result` again
- **Then** the block is shown, then hidden again, and each run says which mode is active

### AC-08: Other hosts

- **Given** the plugin installed in Claude Desktop chat or Codex
- **When** the person uses `rs-feature` or `rs-status`
- **Then** installation and the skills work as today; the module is ignored (verify, or record the result under Open questions)

## Constraints & preserved behavior

- Both plugin manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`) carry the same version.
- `.mcp.json`, `skills/` and `docs/flow-contract.md` do not change.
- The module fails open: any error shows the block as it is.

## Non-functional requirements

- No perceptible delay when a reply is drawn.
- No network access, no files read or written.
- Works wherever the session draws (terminal, desktop app).

## Open questions

- The split into must-have and nice-to-have was not decided; everything is must-have for now (the toggle is the first candidate to defer).
- Do the rs-* skills restate `questions` in plain reply text? If they do, FR-002 could be relaxed. Until confirmed, blocked and asking blocks stay visible.
- While a reply streams, a block that later turns out to be `blocked` is hidden first and appears when complete. Accepted as a short flicker.
- Support diagnosis: a client pasting a reply gets it without the block. Mitigation: Ctrl+O and `/rs-result`.
- Not verified: that a module loads from a marketplace-installed plugin; that the `modules` key coexists with the existing manifest; that Codex and Claude chat ignore it harmlessly (covered by AC-06 and AC-08).
- Which license the new code carries (the repository has none stated for code).
- A manifest needs `"types": "./types/index.d.ts"` for the module's state contract.

## Technical notes from the client

- Variant B: the module lives in `rocksoft-koda`, not in rs-skills and not as a separate plugin.

<details><summary>Reference implementation (tested 11/11, `claude plugin validate` passes)</summary>

`hooks/hooks.json`:

```json
{ "modules": ["./register.tsx"] }
```

`types/index.d.ts`:

```ts
export type RsResultMode = 'hidden' | 'shown'

declare module 'claude-code' {
  interface PluginState {
    'hide-rs-result': { isShown: boolean }
  }
}
```

`hooks/register.tsx`:

```tsx
import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const isShown = atom({ plugin: 'hide-rs-result', key: 'isShown' } as const, false)

const FENCE_OPEN = /^\s*```\s*json[c5]?(?:\s+(\S.*?))?\s*$/i
const FENCE_CLOSE = /^\s*```\s*$/

const hasKey = (body: string, key: string): boolean =>
  new RegExp(`"${key}"\\s*:`).test(body)

const isNamedRsResult = (info: string | undefined): boolean =>
  /(^|\s)rs-result(\s|$)/i.test(info ?? '')

const isRsResult = (info: string | undefined, body: string): boolean =>
  (isNamedRsResult(info) ||
    (/"skill"\s*:\s*"rs-/.test(body) && hasKey(body, 'status'))) &&
  !needsClient(body)

function needsClient(body: string): boolean {
  return (
    /"status"\s*:\s*"blocked"/.test(body) ||
    /"questions"\s*:\s*\[\s*[^\]\s]/.test(body)
  )
}

const looksLikeRsResultSoFar = (info: string | undefined, body: string): boolean =>
  isNamedRsResult(info) ||
  hasKey(body, 'skill') ||
  hasKey(body, 'status') ||
  /^[\s{]*$/.test(body)

const clean = (text: string): string => {
  if (!text.includes('```')) return text
  const lines = text.split('\n')
  const kept: string[] = []
  let removed = false
  for (let i = 0; i < lines.length; i++) {
    const open = FENCE_OPEN.exec(lines[i] ?? '')
    if (open === null) { kept.push(lines[i] ?? ''); continue }
    const info = open[1]
    let close = -1
    for (let j = i + 1; j < lines.length; j++) {
      if (FENCE_CLOSE.test(lines[j] ?? '')) { close = j; break }
    }
    const end = close === -1 ? lines.length : close
    const body = lines.slice(i + 1, end).join('\n')
    const isHidden =
      close === -1 ? looksLikeRsResultSoFar(info, body) : isRsResult(info, body)
    if (!isHidden) {
      kept.push(...lines.slice(i, close === -1 ? lines.length : close + 1))
      i = end
      continue
    }
    removed = true
    i = end
  }
  if (!removed) return text
  return kept.join('\n').replace(/\n{3,}/g, '\n\n').replace(/^\s*\n/, '').replace(/\s+$/, '')
}

export const register: Register = on => {
  let isLocal = false // local interactive sessions only; -p/SDK do nothing

  on('session.start', async ($, e, next) => {
    isLocal = e.isInteractive && e.surface !== null
    if (isLocal) {
      await $.command.register({
        name: 'rs-result',
        description: 'Show or hide the rs-result JSON block in replies',
      })
    }
    return next(e)
  })

  on('command.run', { command: 'rs-result' }, async $ => {
    const shown = !(await read($, isShown))
    await update($, isShown, () => shown)
    return {
      text: shown
        ? 'rs-result JSON: shown.'
        : 'rs-result JSON: hidden (ctrl+o still shows the stored message).',
    }
  })

  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    if (!isLocal || e.props.isSummary || (await read($, isShown))) return next(e)
    const text = clean(e.props.text)
    if (text === e.props.text) return next(e)
    return next({ ...e, props: { ...e.props, text } })
  })
}
```

Tests (`claude plugin test`), one per behavior: full block hidden and `Status:` kept; malformed block (no opening brace) hidden; ordinary JSON visible; unclosed fence hidden while streaming and shown once it proves ordinary; `/rs-result` toggles; contract block (`json rs-result`, no `summary`) hidden; `json rs-result` fence hidden from its opening line; JSON with `status` but no rs-* skill visible; `-p`/SDK session leaves every block untouched; a session that never started hides nothing; blocked block and block with open `questions` stay visible.

</details>

## Metadata

- **Client:** piotr@rocksoft.pl
- **Repository:** Rocksoft Koda Plugin (git@github.com:Rocksoft-IT/rocksoft-koda-plugin.git)
- **Track:** feature
- **Created with:** rocksoft-koda rs-feature 0.2.0

---
<!-- rs-feature:meta -->
- client: piotr@rocksoft.pl
- requested-by: piotr@rocksoft.pl
- track: feature
- plugin: rocksoft-koda/rs-feature unknown
- created: 2026-12-01T14:49:21.672Z

