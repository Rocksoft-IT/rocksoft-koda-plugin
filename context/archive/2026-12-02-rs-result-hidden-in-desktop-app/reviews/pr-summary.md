<!-- preview-link -->

**What this delivers:** The technical status block at the end of Koda replies is now hidden in the Claude desktop app too, not only in the terminal, and whichever way the block is written. The reply text and the `Status:` line stay, blocks that need your answer stay visible, other code in replies is untouched, and `/rs-result` still shows or hides the block. This is version 0.8.1 of the plugin.

## QA brief (for the preview check)
- **Applies to browser QA:** no (plugin for the Claude desktop app and terminal, there is no web preview)

**Status:** Ready to merge once someone has checked in the Claude desktop app that the block is hidden and `/rs-result` toggles it, that a plain `claude -p` run still prints the full block, and that the plugin installs from the marketplace as 0.8.1.
