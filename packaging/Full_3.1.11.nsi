Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
!include "WinVer.nsh"
Name "Vietnamese Subtitle AI Dubber Pro"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Full_Setup_3.1.11.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
SetCompressor zlib
!ifndef RUNTIME_ROOT
  !define RUNTIME_ROOT "..\.work\full-runtime"
!endif
!define MUI_ICON "..\assets\app.ico"
!define MUI_UNICON "..\assets\app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\VietnameseSubtitleAIDubberPro.exe"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "Requires 64-bit Windows."
    Abort
  ${EndIf}
  ${IfNot} ${AtLeastWin10}
    MessageBox MB_OK "Requires Windows 10 or later."
    Abort
  ${EndIf}
FunctionEnd
Section
  SetShellVarContext current
  SetOverwrite on
  ClearErrors
  IfFileExists "$INSTDIR\VietnameseSubtitleAIDubberPro.exe" 0 install
  MessageBox MB_OKCANCEL "Lưu công việc và đóng Video Dubber trước khi cài 3.1.11. Dữ liệu dự án được giữ nguyên." IDOK install
  Abort
  install:
  SetOutPath "$INSTDIR"
  File "${RUNTIME_ROOT}\VietnameseSubtitleAIDubberPro.exe"
  SetOutPath "$INSTDIR\_internal"
  File /r "${RUNTIME_ROOT}\_internal\*"
  IfErrors install_failed
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Vietnamese Subtitle AI Dubber Pro.lnk" "$INSTDIR\VietnameseSubtitleAIDubberPro.exe"
  CreateShortcut "$SMPROGRAMS\Vietnamese Subtitle AI Dubber Pro.lnk" "$INSTDIR\VietnameseSubtitleAIDubberPro.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "Vietnamese Subtitle AI Dubber Pro"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\VietnameseSubtitleAIDubberPro.exe"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "3.1.11"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
  Goto install_done
  install_failed:
  MessageBox MB_OK "Không chép đủ tệp. Đóng ứng dụng và thử lại."
  Abort
  install_done:
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$DESKTOP\Vietnamese Subtitle AI Dubber Pro.lnk"
  Delete "$SMPROGRAMS\Vietnamese Subtitle AI Dubber Pro.lnk"
  DeleteRegKey HKCU "${KEY}"
  Delete "$INSTDIR\VietnameseSubtitleAIDubberPro.exe"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir /r "$INSTDIR\_internal"
  RMDir "$INSTDIR"
SectionEnd
