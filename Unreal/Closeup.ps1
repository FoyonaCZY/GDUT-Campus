[CmdletBinding()]
param([string]$EngineRoot='D:\Epic Games\UE_5.9')
$ErrorActionPreference='Stop'
$root=Join-Path $PSScriptRoot 'GDUTWalk'
$cache=if($env:GDUT_UE_CACHE){$env:GDUT_UE_CACHE}else{Join-Path $PSScriptRoot 'cache'}
$env:TEMP="$cache\Temp"
$env:TMP=$env:TEMP
$env:CUDA_CACHE_PATH="$cache\CUDA"
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',"$cache\DDC",'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',"$cache\Zen",'Process')
$editor="$EngineRoot\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
if(!(Test-Path "$root\SourceArt\Closeup.glb")){throw 'Run node tools/closeup.mjs first'}
$opts=@(('"{0}\GDUTWalk.uproject"' -f $root),('-ExecutePythonScript="{0}\Tools\Closeup.py"' -f $root),'-NoSplash','-Unattended','-NoSound','-NoP4','-RenderOffscreen','-NoLiveCoding','-NoAnalytics','-ResX=1280','-ResY=720','-NoSourceControl',('-ZenDataPath="{0}\Zen"' -f $cache))
$start=Get-Date
$p=Start-Process -FilePath $editor -ArgumentList $opts -WorkingDirectory $root -WindowStyle Hidden -PassThru -Wait
$file=Get-Item "$root\Saved\GDUT-closeup.json"
$data=Get-Content $file -Raw -Encoding utf8|ConvertFrom-Json
if($p.ExitCode -or !$data.completed -or $file.LastWriteTime -lt $start){throw "Street pass failed $($data.error)"}
$data.levels.Campus|ConvertTo-Json
