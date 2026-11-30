# Click Automator Pro v2.0

Download **Click-Automator-Pro-v2.0-Windows-x64.zip**, extract it, and start **ClickAutomatorPro.exe**. The portable release includes the runtime, source, build script, third-party notices, screenshots and audit. Use **F8** to start or toggle playback and **F6** to stop playback or recording.

## Release highlights

- Portrait, landscape and desktop presets are available in **View**. **Rotate window** swaps the window dimensions within your monitor’s work area.
- Cards, controls, toolbars and navigation adapt to the available space. Scrollable tables and compact navigation keep additional controls reachable.
- Switching orientation preserves unsaved control edits and active playback. Normal exit saves the last regular window size.

The v2.0 build retains configurable single clicks, ordered multi-target sequences, mouse and keyboard recording, variable playback speed, JSON import and export, customizable global shortcuts, and run history.

## Verification

The Windows executable passed seven standalone checks under Wine 10. The suite also passed 21 engine tests, 12 GUI tests and nine desktop integration scenarios. The GUI tests exercised all five dashboard pages at seven window sizes. Native Windows hardware and physical tablet rotation remain unverified. The executable is unsigned.

**SHA-256 of the Windows ZIP**

```
c295b0281feea367633204eeb7d865380fbf43a7d7d5066880e440891fa553d3
```

[Installation](https://socialmania99.github.io/Click-Automator-Pro/install.html) · [Guides](https://socialmania99.github.io/Click-Automator-Pro/guides.html) · [Privacy policy](https://socialmania99.github.io/Click-Automator-Pro/privacy.html)

## Chrome extension

[Download the browser extension](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Chrome.zip) or load the [extension folder](extension) unpacked. See the [installation, controls, limits and privacy guide](extension/README.md). Attach Click-Automator-Pro-v2.0-Chrome.zip alongside the Windows ZIP when publishing v2.0.

## Platform previews

Windows now includes a per-user installer. macOS Apple silicon and Intel disk images, Linux X11 AppImage and tar.xz, and an Android APK provide repeated clicks or taps and ordered targets. See the platform support notes and native testing limits in platforms/README.md.

Windows x86 packages

Setup_x86.exe installs the 32-bit application. For portable use, extract Portable_x86.zip and open ClickAutomatorPro.exe with its app and runtime directories alongside it. The x86 binaries were architecture-checked. A native 32-bit Windows launch remains unverified. Chrome Extension is the third row in the platform download table.
