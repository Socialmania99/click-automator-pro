# Click Automator Pro

A Windows x86 and x64 app for repeating clicks, visiting screen positions in order, and recording and replaying mouse and keyboard workflows. The dashboard adapts to desktop, portrait and landscape windows.

| Platform | Format | GitHub download |
|---|---|---|
| Windows x86 | Setup_x86.exe | [Download](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Setup_x86.exe) |
| Windows x86 | Portable_x86 (.zip) | [Download](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Portable_x86.zip) |
| Chrome Extension | Extension (.zip) | [Download](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Chrome.zip) |

**[Download version v2.0 for Windows x64](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Windows-x64.zip)** · [Project website](https://socialmania99.github.io/Click-Automator-Pro/) · [Release notes](https://github.com/Socialmania99/Click-Automator-Pro/releases/tag/v2.0)

![Click Automator Pro desktop dashboard](docs/assets/Dashboard.png)

## Platform downloads

The [platform download table](https://socialmania99.github.io/Click-Automator-Pro/downloads.html) checks the v2.0 GitHub Release and links each uploaded asset. Windows setup and portable, Apple silicon and Intel disk images, Linux X11 packages, Android and Chrome are listed. See [platform support](platforms/README.md) for requirements and verification.

## Install and try one click

1. Download the portable ZIP for your Windows architecture. Right-click it and choose **Extract All**.
2. Open **ClickAutomatorPro.exe** in the extracted folder. Python and the GUI runtime are included.
3. Open a blank Notepad window. In **Single click**, choose **Follow current cursor** and set **Repeat** to one cycle.
4. Point into the document and press **F8**. The default start delay is one second. **F6** stops an active run or recording. You can change both shortcuts in Settings.

[Installation and SHA-256 verification](https://socialmania99.github.io/Click-Automator-Pro/install.html)

## What you can automate

| Mode | Controls |
| --- | --- |
| Single click | Follow the cursor or pick a fixed point. Choose left, middle, right or a side button, single, double or hold, and a fixed or randomized interval. |
| Multi-target | Pick numbered positions, reorder them, set per-target actions and delays, and import or export the sequence as JSON. |
| Record & playback | Capture mouse and optional keyboard input, edit the steps, save recordings, and replay them at 0.5× to 10× speed. |

Run for a set number of cycles, stop after a duration, or continue until stopped. Each mode has recent run history. Resize the dashboard freely or use **View → Portrait**, **Landscape**, **Desktop** or **Rotate window**. Settings include always-on-top, automatic minimization and eight interface languages.

## Documentation

- [Workflow guides](https://socialmania99.github.io/Click-Automator-Pro/guides.html)
- [Controls, file formats and troubleshooting](https://socialmania99.github.io/Click-Automator-Pro/docs.html)
- [Privacy policy and local data removal](https://socialmania99.github.io/Click-Automator-Pro/privacy.html)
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

[Download the browser extension](https://github.com/Socialmania99/Click-Automator-Pro/releases/download/v2.0/Click-Automator-Pro-v2.0-Chrome.zip) or load the [extension folder](extension) unpacked. See the [installation, controls, limits and privacy guide](extension/README.md). Attach Click-Automator-Pro-v2.0-Chrome.zip alongside the Windows ZIP when publishing v2.0.
