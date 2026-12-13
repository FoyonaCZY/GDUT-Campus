[CmdletBinding()]
param([ValidateSet('Unreal','Godot')][string]$Target='Unreal',[string]$GodotTemplate='')
$ErrorActionPreference='Stop'
$base=Split-Path -Parent $PSScriptRoot
$compiler=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if($Target -eq 'Godot') {
    if(!$env:GODOT_BIN){throw 'Set GODOT_BIN before packaging.'}
    if(!(Test-Path -LiteralPath $GodotTemplate -PathType Leaf)){throw 'Pass the 64-bit Godot Windows release export template.'}
    if(!(Test-Path -LiteralPath "$base\game\.godot\uid_cache.bin")){
        & $env:GODOT_BIN --path "$base\game" --editor --import
        if($LASTEXITCODE){throw 'Godot import failed'}
    }
    & $env:GODOT_BIN --headless --path "$base\game" --script res://tools/export.gd
    if($LASTEXITCODE){throw 'Godot PCK build failed'}
    $dest=Join-Path $base 'Windows'
    New-Item -ItemType Directory -Force -Path $dest|Out-Null
    Copy-Item -LiteralPath "$base\.work\GDUT.pck" -Destination "$dest\GDUT.pck"
    Copy-Item -LiteralPath $GodotTemplate -Destination "$dest\GDUT.exe"
    $file="$base\source\launch.cs"
    $out="$base\大学城漫游.exe"
} else {
    $file=@("$base\Unreal\GDUTWalk\Tools\WalkLauncher.cs","$base\Unreal\GDUTWalk\Tools\DisplayOptions.cs")
    $out="$base\虚幻漫游.exe"
}
& $compiler /nologo /target:winexe /codepage:65001 /platform:x64 /r:System.Web.Extensions.dll "/win32icon:$base\source\campus.ico" "/out:$out" $file
if($LASTEXITCODE){throw 'Launcher build failed'}
Write-Output $out
