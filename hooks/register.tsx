import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const isShown = atom({ plugin: 'rocksoft-koda', key: 'isShown' } as const, false)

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

export const clean = (text: string): string => {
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
