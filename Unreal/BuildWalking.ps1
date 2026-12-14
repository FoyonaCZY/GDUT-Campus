[CmdletBinding()]
param([string]$EngineRoot='D:\Epic Games\UE_5.9')
$ErrorActionPreference='Stop'
$UE=$EngineRoot
$projectRoot=Split-Path -Parent $PSScriptRoot
$art=Join-Path $PSScriptRoot 'GDUTWalk'
$proj=Join-Path $art 'GDUTWalk.uproject'
$check=Get-Content -LiteralPath (Join-Path $art 'Saved\GDUT-validation.json') -Raw -Encoding utf8 | ConvertFrom-Json
if(!$check.completed -or $check.native.Count -ne 3){throw 'Run the three-map verification first.'}
$cache=if($env:GDUT_UE_CACHE){[IO.Path]::GetFullPath($env:GDUT_UE_CACHE)}else{Join-Path $PSScriptRoot 'cache'}
$env:TEMP=Join-Path $cache 'Temp'
$env:TMP=$env:TEMP
$env:CUDA_CACHE_PATH=Join-Path $cache 'CUDA'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',(Join-Path $cache 'DDC'),'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',(Join-Path $cache 'Zen'),'Process')
$env:DOTNET_CLI_TELEMETRY_OPTOUT="1"
$env:DOTNET_NOLOGO="1"
$env:DOTNET_CLI_HOME="$cache\dotnet"
$env:NUGET_PACKAGES="$cache\nuget"
$env:uebp_LogFolder="$cache\UATLogs"
$env:uebp_FinalLogFolder="$cache\UATLogs"
$build=Join-Path $projectRoot 'Unreal\Build'
$log=Join-Path $projectRoot '.work\logs\UE-Package.log'
New-Item -ItemType Directory -Path (Split-Path -Parent $log) -Force|Out-Null
$uat=Join-Path $UE 'Engine\Build\BatchFiles\RunUAT.bat'
foreach($where in @($env:DOTNET_CLI_HOME,$env:NUGET_PACKAGES,$env:uebp_LogFolder,$build)){New-Item -ItemType Directory -Path $where -Force|Out-Null}
& (Join-Path $PSScriptRoot 'CompileWalking.ps1') -EngineRoot $EngineRoot
$opts=@("BuildCookRun","-installed","-project=$proj","-noP4","-utf8output","-nocompile","-nocompileuat","-nocompileeditor","-build","-cook","-stage","-package","-pak","-iostore","-compressed","-platform=Win64","-clientconfig=Development","-targetplatform=Win64","-unattended","-archive","-archivedirectory=$build","-map=/Game/GDUT/Campus+/Game/GDUT/CampusEvening+/Game/GDUT/CampusNight","-AdditionalCookerOptions=-unattended -NoLiveCoding -ZenDataPath=$cache\Zen")
& $uat @opts > $log 2>&1
$rc=$LASTEXITCODE
Get-Content $log -Tail 24
"code=$rc"
if($rc){throw "BuildCookRun returned $rc"}
