import { expect, test } from 'claude-code/testing'

type Hook = (...args: any[]) => unknown

// Boots the module under test beneath a stand-in terminal: returns what the
// transcript would draw for a given assistant text, and the command runner.
async function boot($: any, on: (pattern: string, handler: Hook) => unknown, opts: { start?: boolean; interactive?: boolean } = {}) {
  let drawn: string | undefined
  on('session.start', (_$: any, e: any) => e)
  on('command.register', () => ({ value: undefined }))
  on('ui.render', (h$: any, e: any) => {
    drawn = e.props.text
    const { Text } = h$.ui.resolve(e)
    return <Text>{e.props.text}</Text>
  })
  if (opts.start !== false) {
    await $.session.start({ cwd: '/tmp', isInteractive: opts.interactive ?? true, surface: opts.interactive === false ? null : 'terminal' })
  }
  return {
    draw: async (text: string, props: Record<string, unknown> = {}) => {
      drawn = undefined
      await $.ui.render({ component: 'AssistantMessage', props: { text, ...props } })
      return drawn
    },
    toggle: async () => (await $.command.run({ command: 'rs-result' })) as { text: string },
  }
}

const READY = '{\n  "skill": "rs-implement",\n  "status": "ready",\n  "questions": []\n}'
const reply = (block: string) => `Done.\n\n${block}\nStatus: ready`
const fenced = (body: string, info = 'json rs-result') => '```' + info + '\n' + body + '\n```'

test('hides a full rs-result block and keeps the text and the Status line', async ($, on) => {
  const t = await boot($, on)
  expect(await t.draw(reply(fenced(READY)))).toBe('Done.\n\nStatus: ready')
})

test('hides a malformed block that has no opening brace', async ($, on) => {
  const t = await boot($, on)
  const bad = '"skill": "rs-implement",\n"status": "ready"\n}'
  expect(await t.draw(reply(fenced(bad)))).toBe('Done.\n\nStatus: ready')
})

test('leaves ordinary JSON untouched', async ($, on) => {
  const t = await boot($, on)
  const text = `Config:\n${fenced('{ "name": "x", "version": 1 }', 'json')}\nDone.`
  expect(await t.draw(text)).toBe(text)
})

test('hides an unclosed fence while streaming and shows it once it proves ordinary', async ($, on) => {
  const t = await boot($, on)
  expect(await t.draw('Done.\n\n```json\n{\n  "skill": "rs-implement",')).toBe('Done.')
  const ordinary = 'Done.\n\n```json\n{\n  "name": "x"'
  expect(await t.draw(ordinary)).toBe(ordinary)
})

test('/rs-result toggles the block and names the active mode', async ($, on) => {
  const t = await boot($, on)
  const text = reply(fenced(READY))
  expect(await t.draw(text)).toBe('Done.\n\nStatus: ready')
  expect((await t.toggle()).text).toContain('shown')
  expect(await t.draw(text)).toBe(text)
  const hidden = await t.toggle()
  expect(hidden.text).toContain('hidden')
  expect(hidden.text).toContain('ctrl+o')
  expect(await t.draw(text)).toBe('Done.\n\nStatus: ready')
})

test('hides a contract block that carries no summary', async ($, on) => {
  const t = await boot($, on)
  const contract = '{"skill":"rs-plan","status":"ready","change":"x","next":null,"guards":[],"questions":[],"decisions":{"auto":0,"consult":0,"escalated":0}}'
  expect(await t.draw(reply(fenced(contract, 'json rs-result')))).toBe('Done.\n\nStatus: ready')
  expect(await t.draw(reply(fenced(contract, 'json')))).toBe('Done.\n\nStatus: ready')
})

test('hides a json rs-result fence from its opening line', async ($, on) => {
  const t = await boot($, on)
  expect(await t.draw('Done.\n\n```json rs-result')).toBe('Done.')
  expect(await t.draw('Done.\n\n```json rs-result\n{')).toBe('Done.')
})

test('keeps JSON with a status but no rs-* skill', async ($, on) => {
  const t = await boot($, on)
  const text = `Health:\n${fenced('{ "service": "api", "status": "ok" }', 'json')}\nDone.`
  expect(await t.draw(text)).toBe(text)
})

test('leaves every block untouched in a -p / SDK session', async ($, on) => {
  const t = await boot($, on, { interactive: false })
  const text = reply(fenced(READY))
  expect(await t.draw(text)).toBe(text)
})

test('hides nothing in a session that never started', async ($, on) => {
  const t = await boot($, on, { start: false })
  const text = reply(fenced(READY))
  expect(await t.draw(text)).toBe(text)
})

test('keeps a blocked block and a block with open questions visible', async ($, on) => {
  const t = await boot($, on)
  const blocked = reply(fenced('{"skill":"rs-plan","status":"blocked","questions":[]}'))
  expect(await t.draw(blocked)).toBe(blocked)
  const asking = reply(fenced('{"skill":"rs-plan","status":"ready","questions":[{"id":"q1","question":"Which?"}]}'))
  expect(await t.draw(asking)).toBe(asking)
})
