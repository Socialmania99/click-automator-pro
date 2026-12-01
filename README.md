# Click Automator Pro

A Windows x64 app for repeating clicks, visiting screen positions in order, and recording and replaying mouse and keyboard workflows. The dashboard adapts to desktop, portrait and landscape windows.

| Platform | Format | GitHub download |
|---|---|---|
| Windows x64 | Setup | [Download](https://github.com/Socialmania99/click-automator-pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Setup.exe) |
| Windows x64 | Portable ZIP | [Download](https://github.com/Socialmania99/click-automator-pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Windows-x64.zip) |
| Chrome Extension | Extension (.zip) | [Download](https://github.com/Socialmania99/click-automator-pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Chrome.zip) |

**[Download version v2.0 for Windows x64](https://github.com/Socialmania99/click-automator-pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Windows-x64.zip)** · [Project website](https://socialmania99.github.io/click-automator-pro/) · [Release notes](https://github.com/Socialmania99/click-automator-pro/releases/tag/v2.0)

![Click Automator Pro desktop dashboard](docs/assets/Dashboard.png)

## Platform downloads

The [platform download table](https://socialmania99.github.io/click-automator-pro/downloads.html) checks the v2.0 GitHub Release and links each uploaded asset. The release includes Windows x64 setup, Windows x64 portable and the Chrome extension.

## Install and try one click

1. Download the portable ZIP for your Windows architecture. Right-click it and choose **Extract All**.
2. Open **ClickAutomatorPro.exe** in the extracted folder. Python and the GUI runtime are included.
3. Open a blank Notepad window. In **Single click**, choose **Follow current cursor** and set **Repeat** to one cycle.
4. Point into the document and press **F8**. The default start delay is one second. **F6** stops an active run or recording. You can change both shortcuts in Settings.

[Installation and SHA-256 verification](https://socialmania99.github.io/click-automator-pro/install.html)

## What you can automate

| Mode | Controls |
| --- | --- |
| Single click | Follow the cursor or pick a fixed point. Choose left, middle, right or a side button, single, double or hold, and a fixed or randomized interval. |
| Multi-target | Pick numbered positions, reorder them, set per-target actions and delays, and import or export the sequence as JSON. |
| Record & playback | Capture mouse and optional keyboard input, edit the steps, save recordings, and replay them at 0.5× to 10× speed. |

Run for a set number of cycles, stop after a duration, or continue until stopped. Each mode has recent run history. Resize the dashboard freely or use **View → Portrait**, **Landscape**, **Desktop** or **Rotate window**. Settings include always-on-top, automatic minimization and eight interface languages.

## Documentation

- [Workflow guides](https://socialmania99.github.io/click-automator-pro/guides.html)
- [Controls, file formats and troubleshooting](https://socialmania99.github.io/click-automator-pro/docs.html)
- [Privacy policy and local data removal](https://socialmania99.github.io/click-automator-pro/privacy.html)
- [Offline quick start](START-HERE.txt)
- [v2.0 verification report](docs/assets/audit-v2.0.txt)
- [Maintainer publishing guide](PUBLISHING.md)

## Develop on Windows

Install 64-bit Python 3.12 with Tcl/Tk. From the repository root in PowerShell, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Run the engine tests with `py -3.12 -m unittest discover -s tests`. Run `.\.venv\Scripts\python.exe tests\gui_smoke.py` on an isolated Windows desktop for the GUI tests. Run `.\build.cmd` to produce `dist\ClickAutomatorPro.exe`.

## Privacy and license

The app processes input locally. Recordings can contain typed text. Stop capture before entering sensitive information. Settings and recent runs live in `%LOCALAPPDATA%\Click Automator Pro`. Saved recording files live where you choose.

The original project README identifies the project license as MIT. The bundled dependency licenses and original project notice are in [Notices](Notices).

## Chrome extension

[Download the browser extension](https://github.com/Socialmania99/click-automator-pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Chrome.zip) or load the [extension folder](extension) unpacked. See the [installation, controls, limits and privacy guide](extension/README.md). Attach Click-Automator-Pro-v2.0-Chrome.zip alongside the Windows ZIP when publishing v2.0.

## Appearance

Use the sun or moon button to switch between graphite and light gray. Windows keeps the preference in your app profile, the Chrome popup and dashboard share it in extension storage, and the website remembers it in this browser.
