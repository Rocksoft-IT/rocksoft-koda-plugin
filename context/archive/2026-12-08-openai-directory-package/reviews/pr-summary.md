<!-- preview-link -->

**What this delivers:** The repository can now produce the package that is uploaded to the OpenAI Plugin Directory (ChatGPT and Codex). It checks everything it can before building, and stops with a list of every missing or wrong item. The plugin's listing details, review test cases and release notes are filled in, and the version is now 0.10.1. Installing the plugin from this repository in Claude and Codex works exactly as before.

**Your decision is needed on:**
- The sign-in settings OpenAI asks for are added only to the uploaded package, not to the public repository, so nobody's current sign-in can change. Tell us if OpenAI requires them to be identical.
- The test scenarios use tool names taken from the request; please have them checked against the real Koda server before submitting.

**Before you can submit:** the package cannot be built yet. We still need the logo and icon images, live terms and support pages, and the demo recording link. The build says exactly what is missing.

## QA brief (for the preview check)
- **Applies to browser QA:** no (documentation, metadata and a build tool; nothing renders in a browser)

**Status:** Ready to merge; nothing to check by hand.
