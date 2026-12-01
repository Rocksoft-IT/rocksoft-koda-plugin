<!-- preview-link -->

**What this delivers:** When you run Koda skills in Claude Code on your own computer, replies no longer end with the technical `rs-result` data block. You still see the answer text and the `Status:` line. If a step is blocked or is asking you a question, the block stays visible so nothing is missed. A new `/rs-result` command shows or hides the block (hidden by default) and tells you which mode is on.

Only what is drawn on your screen changes; what is stored, what the assistant receives, automated runs, Codex and Claude chat behave exactly as before. The version number is not raised in this part; that is a separate step released only after an install check.

**Status:** Ready to merge once you have checked it in a local Claude Code session.

## QA brief (for the preview check)
- **Applies to browser QA:** no (a local Claude Code terminal feature, nothing renders in a browser)
- **Status of manual check:** done by a person in a local session started with `claude --plugin-dir .`
  1. Run a Koda skill that ends with a `ready` result -> text and `Status:` line show, no JSON block
  2. Trigger or view a `blocked` result, or one with open questions -> the block stays visible
  3. Type `/rs-result` -> block appears and the message says "shown"; type it again -> block hidden and the message says "hidden"
