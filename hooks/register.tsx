import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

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

const isRsResult = (lang: string, rest: string, body: string): boolean =>
  (isNamedRsResult(lang, rest) ||
    (/"skill"\s*:\s*"rs-/.test(body) && hasKey(body, 'status'))) &&
  !needsClient(body)

function needsClient(body: string): boolean {
  return (
    /"status"\s*:\s*"blocked"/.test(body) ||
    /"questions"\s*:\s*\[\s*[^\]\s]/.test(body)
  )
}

// An unclosed fence (a reply still streaming) is hidden while it could still
// turn out to be an rs-result; an empty bare fence is not.
const looksLikeRsResultSoFar = (lang: string, rest: string, body: string): boolean =>
  isNamedRsResult(lang, rest) ||
  hasKey(body, 'skill') ||
  hasKey(body, 'status') ||
  (/^json/i.test(lang) && /^[\s{]*$/.test(body))

export const clean = (text: string): string => {
  if (!text.includes('```')) return text
  const lines = text.split('\n')
  const kept: string[] = []
  let removed = false
  for (let i = 0; i < lines.length; i++) {
    const open = FENCE_OPEN.exec(lines[i] ?? '')
    if (open === null) { kept.push(lines[i] ?? ''); continue }
    const lang = open[1] ?? ''
    const rest = open[2] ?? ''
    let close = -1
    for (let j = i + 1; j < lines.length; j++) {
      if (FENCE_CLOSE.test(lines[j] ?? '')) { close = j; break }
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
  if (!removed) return text
  return kept.join('\n').replace(/\n{3,}/g, '\n\n').replace(/^\s*\n/, '').replace(/\s+$/, '')
}

export const register: Register = on => {
  // No gate on the session: ui.render fires only where something draws, so a
  // -p or SDK run never reaches it and its output keeps the block.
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
    if (e.props.isSummary || (await read($, isShown))) return next(e)
    const text = clean(e.props.text)
    if (text === e.props.text) return next(e)
    return next({ ...e, props: { ...e.props, text } })
  })
}
