param([string]$Model)
$ErrorActionPreference='Stop'
if (!$Model) {
 Add-Type -AssemblyName System.Windows.Forms
 $pick=New-Object System.Windows.Forms.OpenFileDialog
 $pick.Filter='Single mesh GLB|*.glb'
 if ($pick.ShowDialog() -ne 'OK'){exit 0}
 $Model=$pick.FileName
}
$src=Get-Item -LiteralPath $Model
if ($src.Extension -ne '.glb'){throw 'Select a GLB file.'}
$paths=@($env:BLENDER_EXE,"$PSScriptRoot\blender\blender.exe","$PSScriptRoot\..\blender\blender.exe")
$paths+=@(Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender *\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | ForEach-Object FullName)
$paths+=@(Get-Command blender.exe -ErrorAction SilentlyContinue | ForEach-Object Source)
$exe=$paths | Where-Object {$_ -and (Test-Path -LiteralPath $_ -PathType Leaf)} | Select-Object -First 1
if (!$exe){throw 'Set BLENDER_EXE to the full path of blender.exe.'}
$env:USERPROFILE=$env:TEMP
$env:HOME=$env:TEMP
& $exe -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$PSScriptRoot\trace.py" -- $src.FullName "$PSScriptRoot\Results"
exit $LASTEXITCODE

