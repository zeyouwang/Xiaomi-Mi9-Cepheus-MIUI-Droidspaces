@echo off
setlocal
cd /d "%~dp0"
if exist Mi9Boot.exe (echo Output exists. Use a fresh folder. & exit /b 1)
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /platform:x64 /debug- /optimize+ /codepage:65001 /out:Mi9Boot.exe /r:System.Drawing.dll /r:System.Windows.Forms.dll Mi9Boot.cs
exit /b %errorlevel%
