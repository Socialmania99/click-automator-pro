Target x86-unicode
Unicode True
Name "Click Automator Pro x86 v2.0"
OutFile "Setup_x86.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\Click Automator Pro x86"
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section
 SetOutPath "$INSTDIR"
 File /r "bundle\*.*"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateShortcut "$SMPROGRAMS\Click Automator Pro x86.lnk" "$INSTDIR\ClickAutomatorPro.exe"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro-x86" "DisplayName" "Click Automator Pro x86"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro-x86" "DisplayVersion" "2.0"
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro-x86" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
 Delete "$INSTDIR\ClickAutomatorPro.exe"
 RMDir /r "$INSTDIR\app"
 RMDir /r "$INSTDIR\runtime"
 RMDir /r "$INSTDIR\Notices"
 Delete "$INSTDIR\Uninstall.exe"
 Delete "$SMPROGRAMS\Click Automator Pro x86.lnk"
 RMDir "$INSTDIR"
 DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ClickAutomatorPro-x86"
SectionEnd
