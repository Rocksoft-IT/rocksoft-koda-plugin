// Text-level consistency checks for the rs-feature attachments feature: the
// limits and the tool names must not drift between the skill, the issue
// template and the contract document. No network, no hooks module.
//
// Run with: node --test tests/rs-feature-attachments.test.mjs
// (`claude plugin test .` runs only *.test.ts(x) in a sandbox that cannot read
// files, so this check lives beside it as a plain node:test file.)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const read = (path) => readFileSync(new URL(`../${path}`, import.meta.url), 'utf8')

const skill = read('skills/rs-feature/SKILL.md')
const template = read('skills/rs-feature/references/issue-template.md')
const contract = read('docs/flow-contract.md')

const NAME_PATTERN = '^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$'
const EXTENSIONS = 'md, txt, csv, json, yaml, yml, xml, html'

// The text of Step 6 (from its heading up to the Guardrails), line breaks folded.
const step6 = skill
  .slice(skill.indexOf('### Step 6'), skill.indexOf('## Guardrails'))
  .replace(/\s+/g, ' ')

test('the skill, the template and the contract all name upload_attachment', () => {
  assert.ok(skill.includes('upload_attachment'))
  assert.ok(template.includes('upload_attachment'))
  assert.ok(contract.includes('upload_attachment'))
})

test('the skill and the contract state every attachment limit', () => {
  for (const [name, text] of [['skill', skill], ['contract', contract]]) {
    assert.ok(text.includes('60 000'), `${name}: 60 000 bytes`)
    assert.ok(text.includes(EXTENSIONS), `${name}: extensions`)
    assert.ok(text.includes(NAME_PATTERN), `${name}: name pattern`)
  }
  assert.ok(skill.includes('At most 5 files'))
  assert.ok(skill.includes('At most 60 KB'))
  assert.ok(contract.includes('najwyżej 5'))
  assert.ok(contract.includes('najwyżej 60 KB'))
})

test('the template has an Attachments section with the issue-number path, after Constraints', () => {
  const at = template.indexOf('## Attachments')
  assert.ok(at > -1)
  assert.ok(at > template.indexOf('## Constraints & preserved behavior'))
  assert.ok(at < template.indexOf('## Non-functional requirements'))
  assert.ok(template.includes('context/attachments/<issue-number>/<name>'))
})

test('the skill never instructs calling the forbidden tools', () => {
  // Each forbidden tool may be named only inside a prohibition.
  for (const tool of ['attach_files_to_issue', 'create_spec_pr', 'create_change_pr']) {
    assert.ok(skill.includes(tool), `${tool} is named`)
    assert.match(skill, new RegExp(`never call[^.]*${tool}`, 'i'), `${tool} only in a prohibition`)
    assert.doesNotMatch(skill, new RegExp(`(?<!never )call \`${tool}\``, 'i'), `${tool} is never called`)
  }
})

test('attachments is set only on create_feature_issue', () => {
  const fields = skill.match(/^- `attachments`:.*$/gm) ?? []
  assert.equal(fields.length, 1)
  // The field sits in the create_feature_issue argument list, after `feature`.
  const args = step6.slice(step6.indexOf('Each call uses:'))
  assert.ok(args.indexOf('- `attachments`') > args.indexOf('- `feature`'))
  // No other tool gets an attachments argument.
  assert.doesNotMatch(skill, /(list_repositories|get_repository_context)[^.\n]*attachments:/)
})

test('Step 6 asks for the yes before uploading, and uploads before creating the issue', () => {
  const confirmation = step6.indexOf('Shall I')
  const nothingBeforeYes = step6.indexOf('Nothing is uploaded before the yes')
  const upload = step6.indexOf('call `upload_attachment` once per file')
  const create = step6.indexOf('`create_feature_issue` with `attachments:')
  for (const at of [confirmation, nothingBeforeYes, upload, create]) assert.ok(at > -1)
  assert.ok(confirmation < upload)
  assert.ok(nothingBeforeYes < upload)
  assert.ok(upload < create)
})

test('Step 2b sits between Step 2 and Step 3 and no step is renumbered', () => {
  const at = (heading) => skill.indexOf(heading)
  assert.ok(at('### Step 2:') < at('### Step 2b:'))
  assert.ok(at('### Step 2b:') < at('### Step 3:'))
  assert.equal(skill.match(/^### Step [0-6]/gm).length, 8)
})
