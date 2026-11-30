# Publish Click Automator Pro

The source is in the repository root, the extension is in extension/, and GitHub Pages serves main /docs. Enable that source in Settings → Pages.

The release-assets folder in the GitHub kit contains all ten platform packages and SHA256SUMS-v2.0.txt. The Windows x86 installer, portable x86 ZIP and Chrome extension are the first three entries on the website. Upload the files under their existing names so the direct links resolve.

The repository release workflow verifies checksums, creates the combined release ZIP and publishes the individual downloads and GitHub kit to the v2.0 release. It can be run from Actions after a draft release exists. Keep the Android signing key private.
