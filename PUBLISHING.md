# Maintainer publishing guide

## Repository upload

The repository kit has a `repository` folder containing the source, README, release notes, build files, tests, notices and website. Upload the **contents** of that folder to the repository root, preserving subdirectories and dotfiles. The separate `release-assets` folder contains the Windows distribution and its checksum. Attach these files to a GitHub Release.

## Website on GitHub Pages

1. Commit the source and the entire `docs` directory to `main`. All site assets are local and the pages use relative navigation.
2. In **Settings → Pages → Build and deployment**, select **Deploy from a branch**, then **main** and **/docs**. Save.
3. Wait for the Pages deployment to finish. Open <https://socialmania99.github.io/Click-Automator-Pro/> and test Download, Install, Guides, Docs and Privacy. Edits to `docs` on the publishing branch trigger a new deployment.

## Release the Windows ZIP

1. Test the Windows source and build using the root README. For the supplied v2.0 release, use the verified Windows ZIP and checksum from the kit.
2. Under **Releases**, create a release tagged `v2.0` at the matching source commit. Use `RELEASE-NOTES.md` for the description. Attach the Windows ZIP and `SHA256SUMS.txt`. Publish the release. For a later build, create a new version and checksum.
3. Match the versioned release URLs, file names and SHA-256 references in the README and website to that exact release. Verify that the downloaded asset’s SHA-256 matches the published checksum.

## Repository About fields

**Description**  
Portable Windows click automation with configurable mouse actions, ordered targets, macro recording and a responsive desktop dashboard.

**Website**  
https://socialmania99.github.io/Click-Automator-Pro/

## Chrome extension

[Download the browser extension](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Chrome.zip) or load the [extension folder](extension) unpacked. See the [installation, controls, limits and privacy guide](extension/README.md). Attach Click-Automator-Pro-v2.0-Chrome.zip alongside the Windows ZIP when publishing v2.0.

## Platform release assets

Upload every file named in docs/assets/SHA256SUMS-v2.0.txt to the same v2.0 release, plus the checksum file. The current GitHub kit includes all these assets except the Windows setup executable, which is a separate download on the private platform page. Publish the source at the matching commit. The public downloads table discovers exact uploaded filenames from GitHub. If re-signing the APK, regenerate the checksum before publication.

Windows x86 packages

Setup_x86.exe installs the 32-bit application. For portable use, extract Portable_x86.zip and open ClickAutomatorPro.exe with its app and runtime directories alongside it. The x86 binaries were architecture-checked. A native 32-bit Windows launch remains unverified. Chrome Extension is the third row in the platform download table.
