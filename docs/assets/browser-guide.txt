# Click Automator Pro v2.0 for Chrome

Extract the extension ZIP to a folder you will keep. Open chrome://extensions, turn on Developer mode, choose **Load unpacked**, and select the folder containing manifest.json. Organization-managed Chrome installations may restrict this option.

Open an HTTP or HTTPS page and click the extension icon to select that tab. **Full dashboard** opens a larger workspace for the same target. The sun/moon button switches themes across both interfaces and remembers your choice.

## Workflows

- **Single click** follows the last pointer location on the page or uses fixed viewport coordinates (CSS pixels measured from the top left). Select a button, single, double or hold, interval, timing/position offset and repeat limit. Set a start delay for time to move into position.
- **Multi-target** → **Pick targets**. Click elements in the intended order, press Escape, reopen the extension and select **Use captured steps**. Expand Edit target to change its button, action, hold or interval. Reorder or remove rows, then Start.
- **Recording** → **Record page**. Interact with the page, then press Escape. Reopen the popup and choose **Use captured steps** to keep the capture. Review steps, choose speed and replay. Form edits are captured when a supported field commits its change. Optional mouse movement and non-printing key events can be recorded. Password and marked payment/one-time-code fields are excluded. Stop before entering sensitive information elsewhere.
- Use Count, Duration or Continuous. Stop in the popup or dashboard, or press Escape on the selected page. Chrome command defaults are Alt+Shift+8 (toggle) and Alt+Shift+6 (stop). Customize them at chrome://extensions/shortcuts.
- Import/export browser workflow JSON for reusable tasks. Browser workflows refer to page elements; desktop JSON uses screen coordinates and a different format. Captured steps are temporary until collected. Run history is kept in the page for the latest 30 operations.

## Scope and privacy

Actions operate in the selected page’s top-level document. Navigation or reload ends the run and clears temporary capture and history. Select the new page again to start a workflow there. A changed page structure can invalidate a picked target. Chrome system pages, other applications, native dialogs, browser chrome, cross-origin frames and closed shadow trees are outside the runner. Synthetic DOM events may be ignored by sites requiring trusted input. Right/middle button events, movement and keyboard replay reach page listeners; native context menus, physical cursor movement, keyboard shortcuts, drag-and-drop and the full desktop input stream are outside this release.

The extension requests activeTab, scripting and storage. It injects its runner after you open it on a page. Theme, controls and collected workflows stay in this browser profile. Saved workflows can include form text and selectors. Remove the extension to delete extension storage, and separately delete exported JSON files. There is no account, analytics, remote code or upload service.

## Verification

Chromium fixture tests exercised the production page runner for counted repeat clicks, picking and replay, recording and replay, and continuous cancellation. Popup and dashboard theme tests used fixture storage. Browser policy in the test environment blocked installing the unpacked extension, so the complete toolbar activation and Chrome permission flow still needs a test in an installation allowing unpacked extensions.

## Appearance

Use the sun or moon button to switch between graphite and light gray. Windows keeps the preference in your app profile, the Chrome popup and dashboard share it in extension storage, and the website remembers it in this browser.
