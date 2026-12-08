<!-- preview-link -->

**What this delivers:** The plugin is now ready for the Anthropic plugin directory check. It carries the MIT licence, a link to the privacy policy and a marketplace description, and is released as version 0.8.2. Nothing changes in how the plugin works for users.

**Your decision is needed on:**
- The local validator does not apply the directory's own rules for hooks modules (`hooks/register.tsx`), so the developer portal's validation still has to confirm them. Please check that result when you submit.
- The privacy policy link points to https://rocksoft.pl/privacy. That page must exist before you submit the plugin; this change does not create it.
- The icon is still missing, as agreed. It will be supplied separately and is the only remaining validator complaint.

## QA brief (for the preview check)
- **Applies to browser QA:** no (packaging metadata only, nothing renders in a browser)

**Status:** Ready to merge once the privacy page is published; nothing to check by hand on a preview.
