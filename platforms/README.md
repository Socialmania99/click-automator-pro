# v2.0 platform editions

Windows Setup installs the audited Windows portable executable per user. Compile setup.nsi with NSIS 3.11+ and ClickAutomatorPro.exe in its directory. A silent Wine install reproduced the original executable byte for byte.

Linux AppImage and tar.xz contain the same Python/Tk X11 app. Both use system Python 3/Tk, libX11 and libXtst. The extracted AppImage completed a real click in an X11 test window. Wayland is unsupported.

The macOS packages have separate Go launchers targeting darwin/arm64 and darwin/amd64 and use system JavaScript for Automation and Core Graphics. Both HFS+ images were unpacked and the embedded launchers compared with the matching Mach-O executables. They require macOS 12+, Accessibility access and native testing. They are not notarized.

Android requires API 26+. The APK was built against API 35 and signature-verified. It uses an explicitly enabled accessibility service to tap entered coordinates, with a visible Stop control. No screen contents or network permissions are requested. Device testing remains pending. Before public distribution, use your own securely retained signing key so future updates can use the same certificate.

macOS, Linux and Android implement repeated actions and ordered positions. They do not include the entire Windows recorder, history and settings suite.

Windows x86 packages

Setup_x86.exe installs the 32-bit application. For portable use, extract Portable_x86.zip and open ClickAutomatorPro.exe with its app and runtime directories alongside it. The x86 binaries were architecture-checked. A native 32-bit Windows launch remains unverified. Chrome Extension is the third row in the platform download table.
