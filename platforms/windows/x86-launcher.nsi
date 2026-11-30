Target x86-unicode
Unicode True
Name "Click Automator Pro v2.0"
OutFile "bundle/ClickAutomatorPro.exe"
RequestExecutionLevel user
SilentInstall silent
AutoCloseWindow true
Section
 SetOutPath "$EXEDIR\app"
 ExecWait '"$EXEDIR\runtime\pythonw.exe" "$EXEDIR\app\main.py"' $0
 SetErrorLevel $0
SectionEnd
