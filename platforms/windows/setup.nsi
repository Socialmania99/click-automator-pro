Target amd64-unicode
Unicode True
Icon "app_icon.ico"
UninstallIcon "app_icon.ico"
Name "Click Automator Pro v2.0"
OutFile "Click-Automator-Pro-v2.0-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Click Automator Pro"
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section
 SetOutPath "$INSTDIR"
 File "ClickAutomatorPro.exe"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateShortcut "$SMPROGRAMS\Click Automator Pro.lnk" "$INSTDIR\ClickAutomatorPro.exe"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro" "DisplayName" "Click Automator Pro"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro" "DisplayVersion" "2.0"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
 Delete "$INSTDIR\ClickAutomatorPro.exe"
 Delete "$INSTDIR\Uninstall.exe"
 Delete "$SMPROGRAMS\Click Automator Pro.lnk"
 RMDir "$INSTDIR"
 DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro"
SectionEnd
