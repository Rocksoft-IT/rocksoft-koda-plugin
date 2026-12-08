---
change_id: rs-result-hidden-in-desktop-app
title: Hide the rs-result block in the Claude desktop app too
status: archived
created: 2026-12-02
updated: 2026-12-02
archived_at: 2026-12-02T10:09:08Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/24

<!-- rs-feature · track: quick · client: piotr@rocksoft.pl · repository: Rocksoft Koda Plugin -->

## Summary

`rocksoft-koda` 0.8.0 (issue #21) was meant to hide the `json rs-result` block from assistant replies in local Claude Code sessions. In the Claude desktop app the block is still shown in full. Two defects in the hooks module cause this; both are reproduced by tests. Fix them and release as 0.8.1.

## Problem & context

- **Current behavior:** in the Claude desktop app (Code tab) a skill reply that ends with the compact block, for example `{"skill":"rs-orchestrator","status":"ready","change":"azure-shared-layer",...}` followed by `Status: ready`, is drawn in full as a code block. `/rs-result` is likely missing from the slash menu in that session.
- **Cause 1 — the session-start gate.** The module sets `isLocal = e.isInteractive && e.surface !== null` in `session.start` and does nothing unless it is true. The desktop app drives Claude Code through the SDK, so its session starts with `isInteractive: false` and no surface (a surface attaches later). The module therefore treats the desktop app as a server session: it neither hides the block nor registers `/rs-result`. The gate is also unnecessary: `ui.render` fires only where a surface draws, so a `-p` run or the SDK never renders and a server's output cannot be affected.
- **Cause 2 — the fence is too narrow.** The module recognizes only a fence that starts with `json`. The model may also write `` ```rs-result `` or a bare `` ``` `` (the failing reply shows no language label).
- **Evidence:** the 0.8.0 module, run against new tests that use the exact text from the failing reply, fails all three. With only the gate removed, two of the three pass and the fence-variants test still fails.

## Scope

### In scope

1. Remove the session-start gate. The module decides per render: `ui.render` on `AssistantMessage` hides the block wherever a surface draws it. `/rs-result` is registered at every `session.start`.
2. Recognize every fence the model writes for the block: no language, `json`, `jsonc`, `json5`, or `rs-result`, with or without extra words (for example `` ```json rs-result ``). A fence in any other language is kept whole and skipped, so its closing fence is never read as an opening one.
3. Keep hiding by content: a fence named `rs-result`, or a body that names an rs-* skill (`"skill": "rs-..."`) and a `"status"`. Keep visible a block that is `blocked` or has a non-empty `questions` (unchanged from 0.8.0).
4. While a reply streams, hide an unclosed fence that is named `rs-result` or already shows `"skill"` or `"status"`; an unclosed JSON fence that is still empty is hidden too; an unclosed bare fence is not hidden.
5. Replace the two gate tests in `tests/register.test.tsx` ("leaves every block untouched in a -p / SDK session", "hides nothing in a session that never started") with the three tests below. Keep the other nine.
6. Update wording in the README, `USAGE.md` and `tech-stack.md` wherever they say the module works only in a local or interactive session: it works wherever a surface draws (terminal, desktop app, editor).
7. Bump both manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`) from 0.8.0 to 0.8.1.

### Out of scope (non-goals)

- Changing the rs-skills contract, its Stop hook, or the repository bundle tooling.
- Hiding anything other than the `rs-result` block.
- Codex support for the module.
- Any change to what the model, Cezar or a `-p`/SDK run receives or prints.

## Acceptance criteria

### AC-01: The block is hidden in the desktop app

- **Given** `rocksoft-koda` 0.8.1 in a session that starts without a surface and with `isInteractive: false` (as the desktop app starts), with a surface attached afterwards
- **When** a skill reply ends with the block and `Status: ready`, fenced as `` ```json rs-result ``, `` ```json ``, `` ```rs-result `` or a bare `` ``` ``
- **Then** the transcript shows the reply text and `Status: ready` but not the block, on every surface (terminal, desktop, vscode, mobile)

### AC-02: Other code is untouched

- **Given** the same session
- **When** a reply contains a `python` block, a bare block of ordinary code, and a `python` block that contains `{"skill": "rs-x", "status": "ok"}`, and the bare block is followed by an rs-result block
- **Then** the three code blocks are shown as written and only the rs-result block is removed; a bare fence that is still empty while streaming is shown

### AC-03: `/rs-result` exists and toggles

- **Given** the same session
- **When** the person runs `/rs-result` twice
- **Then** the block is shown, then hidden again, and each run names the active mode

### AC-04: Blocks that need the client stay visible

- **Given** the same session
- **When** the block has status `blocked`, or `questions` is non-empty
- **Then** it stays visible

### AC-05: Server runs are untouched

- **Given** a real `claude -p` or SDK run with no surface and `rocksoft-koda` 0.8.1 installed
- **When** a skill reply ends with the block
- **Then** the output contains the full block and `Status:` line, identical to a run without the plugin (verify before releasing)

### AC-06: Release

- **Given** AC-01 to AC-05 pass
- **When** the version is bumped
- **Then** both manifests read 0.8.1 and the plugin installs from the marketplace

## Constraints & preserved behavior

- The stored message, Ctrl+O, and what the model sees stay unchanged; the module only rewrites the text a surface draws and fails open.
- `hooks/hooks.json`, `.mcp.json`, `skills/` and `docs/flow-contract.md` do not change.
- Both plugin manifests carry the same version.

## Open questions

- Not observed live: the exact `session.start` values in the desktop app (concluded from the types' documentation, from the session being started by a program, and from the failing screenshot), and the exact fence the model wrote in the failing reply. Both fixes cover either case.
- Still not verified: a real `claude -p` run with the module installed (AC-05).
- A session that was open when 0.8.0 was installed needs `/reload-plugins` or a new session to load it.

## Technical notes from the client

<details><summary>Reference implementation (corrected module, 12 tests pass)</summary>

`hooks/register.tsx` (the state key keeps the shipped plugin name `rocksoft-koda`):

```tsx
import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// Display only: this rewrites what the transcript draws. The stored message
// (ctrl+o) and what the model sees are never touched.
//
// `ui.render` fires only where a surface draws. A `-p` run or the SDK with no
// surface never draws, so nothing here runs and a server's output keeps its
// JSON. The desktop app drives Claude Code through the SDK, so its session
// starts with no surface and `isInteractive: false`: do not gate on the
// session start, only on the render a surface asks for.

// false = the rs-result block is hidden (the default).
const isShown = atom({ plugin: 'rocksoft-koda', key: 'isShown' } as const, false)

// Any fence: ```lang info.
const FENCE_OPEN = /^\s*```\s*([^\s`]*)\s*(.*?)\s*$/
const FENCE_CLOSE = /^\s*```\s*$/

// Only a fence with no language, a JSON one, or one named rs-result can be an
// rs-result; every other fence is kept whole.
const CANDIDATE_LANG = /^(|json[c5]?|rs-result)$/i

const hasKey = (body: string, key: string): boolean =>
  new RegExp(`"${key}"\\s*:`).test(body)

const isNamedRsResult = (lang: string, rest: string): boolean =>
  /(^|\s)rs-result(\s|$)/i.test(`${lang} ${rest}`)

// `questions` are written for the client (rs-core §2): a block that is
// `blocked`, or has a non-empty `questions`, stays visible.
const needsClient = (body: string): boolean =>
  /"status"\s*:\s*"blocked"/.test(body) ||
  /"questions"\s*:\s*\[\s*[^\]\s]/.test(body)

const isRsResult = (lang: string, rest: string, body: string): boolean =>
  (isNamedRsResult(lang, rest) ||
    (/"skill"\s*:\s*"rs-/.test(body) && hasKey(body, 'status'))) &&
  !needsClient(body)

// An unclosed fence (a reply still streaming) is hidden while it could still
// turn out to be an rs-result.
const looksLikeRsResultSoFar = (lang: string, rest: string, body: string): boolean =>
  isNamedRsResult(lang, rest) ||
  hasKey(body, 'skill') ||
  hasKey(body, 'status') ||
  (/^json/i.test(lang) && /^[\s{]*$/.test(body))

const clean = (text: string): string => {
  if (!text.includes('```')) {
    return text
  }

  const lines = text.split('\n')
  const kept: string[] = []
  let removed = false

  for (let i = 0; i < lines.length; i++) {
    const open = FENCE_OPEN.exec(lines[i] ?? '')

    if (open === null) {
      kept.push(lines[i] ?? '')
      continue
    }

    const lang = open[1] ?? ''
    const rest = open[2] ?? ''

    let close = -1
    for (let j = i + 1; j < lines.length; j++) {
      if (FENCE_CLOSE.test(lines[j] ?? '')) {
        close = j
        break
      }
    }

    const end = close === -1 ? lines.length : close
    const body = lines.slice(i + 1, end).join('\n')
    const isHidden =
      CANDIDATE_LANG.test(lang) &&
      (close === -1
        ? looksLikeRsResultSoFar(lang, rest, body)
        : isRsResult(lang, rest, body))

    if (!isHidden) {
      // Any other block: keep it whole and skip past it so its closing fence
      // is never read as an opening one.
      kept.push(...lines.slice(i, close === -1 ? lines.length : close + 1))
      i = end
      continue
    }

    removed = true
    i = end
  }

  if (!removed) {
    return text
  }

  return kept
    .join('\n')
    .replace(/\n{3,}/g, '\n\n')
    .replace(/^\s*\n/, '')
    .replace(/\s+$/, '')
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'rs-result',
      description: 'Show or hide the rs-result JSON block in replies',
    })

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
    // A summary row is the model's text condensed, not the block itself; or the
    // person asked to see the block: leave it.
    if (e.props.isSummary || (await read($, isShown))) {
      return next(e)
    }

    const text = clean(e.props.text)

    if (text === e.props.text) {
      return next(e)
    }

    return next({ ...e, props: { ...e.props, text } })
  })
}
```

Fixture used by the three new tests (the block from the failing reply, shortened):

```text
{"skill":"rs-orchestrator","status":"ready","change":"azure-shared-layer","path":"full","issue":null,
 "increments":[],
 "client_note":"Wspólna warstwa Azure jest zmergowana.",
 "next":null,
 "guards":[{"kind":"decision-to-verify","items":["#359: osobna aplikacja GitHub (zalecana)"]}],
 "questions":[],
 "decisions":{"auto":0,"consult":0,"escalated":0}}
```

The three tests, each started the way the desktop app starts (no surface, `isInteractive: false`, then a surface attached): (1) the block is hidden on all four surfaces when written as `` ```json rs-result `` after a line of reply text and before `Status: ready`, leaving `Podsumowanie:` and `Status: ready`; (2) the same fixture is hidden under each of `` ```json rs-result ``, `` ```json ``, `` ```rs-result `` and a bare `` ``` ``; (3) other code blocks stay untouched and an unclosed bare fence stays visible while streaming.

</details>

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
- plugin: rocksoft-koda/rs-feature unknown
- created: 2026-12-02T10:04:15.721Z

