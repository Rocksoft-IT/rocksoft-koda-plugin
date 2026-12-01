<!-- preview-link -->

**What this delivers:** This is the release step for the feature that hides the technical `rs-result` data block in local Claude Code sessions: it raises the plugin version from 0.7.0 to 0.8.0 so that installed clients pick the feature up. It builds on the previous part and is released after it.

**Your decision is needed on:**
- Do not merge this part until you have installed the plugin from the marketplace on a clean Claude Code and confirmed that the `/rs-result` command exists, the block is hidden, and `rs-feature`, `rs-status` and the connector work with no new sign-in steps. If anything fails, leave it unmerged and the version stays 0.7.0.
- Please also try installation and `rs-feature`/`rs-status` in Claude Desktop chat and in Codex (they should work as before and ignore the new feature) and note the result here.

## QA brief (for the preview check)
- **Applies to browser QA:** no (a version change for a local Claude Code plugin, nothing renders in a browser)

**Status:** Not ready: waiting for the install check described above.
