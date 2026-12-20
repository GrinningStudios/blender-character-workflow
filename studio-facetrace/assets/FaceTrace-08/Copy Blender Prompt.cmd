@echo off
setlocal
set "FT_MODEL=%~f1"
set "FT_TOOL=%~dp0"
powershell.exe -NoProfile -STA -Command "$ErrorActionPreference='Stop'; $m=$env:FT_MODEL; if (!$m) {$m='[Choose my current model before starting]'}; $t=Get-Content -LiteralPath (Join-Path $env:FT_TOOL 'Blender Prompt.txt') -Raw; $t=$t.Replace('{{MODEL}}',$m).Replace('{{TOOL}}',$env:FT_TOOL); Set-Clipboard -Value $t"
if errorlevel 1 (
 echo Copy failed. Open Blender Prompt.txt and copy the text manually.
) else (
 echo Prompt copied. Paste it into Codex and review the paths before sending.
)
pause
