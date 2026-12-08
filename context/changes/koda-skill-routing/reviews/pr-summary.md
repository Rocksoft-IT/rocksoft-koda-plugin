<!-- preview-link -->

**What changed after your feedback:** You were right: the current version is already released from another change, so this part would have shipped under the same number and teams on it would not have received the update. The Koda version is now 0.9.0 for this part (the latest released version is 0.8.3), in both Claude Code and Codex and in the documentation.

**What this delivers:** Teams that add the Koda marketplace to their repository now get the Rocksoft workflow tools (plan, build, review, archive) installed together with Koda in Claude Code and Codex, plus a setup guide that shows the one-time team configuration for both. This is the first part of two; the automatic routing of requests comes in the next part, which builds on this one and is released after it.

**Your decision is needed on:**
- The workflow tools are pinned to release 3.2.0 of the Rocksoft distribution repository, which is not published yet. Please merge this part only once that release exists; until then installing the updated Koda would fail to find the workflow tools. Tell us if a different release should be pinned.
- Automatic updates for Claude Code can be switched on in the team settings, but Claude documents this only for centrally managed setups, so developers may need to enable it once themselves. The guide says so.

## QA brief (for the preview check)
- **Applies to browser QA:** no (documentation and plugin configuration only, nothing renders in a browser)

**Status:** Ready to merge once release 3.2.0 of the distribution repository is published.
