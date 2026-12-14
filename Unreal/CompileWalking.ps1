[CmdletBinding()]
param([Parameter(Mandatory)][string]$EngineRoot)
$ErrorActionPreference='Stop'
$root=Join-Path $PSScriptRoot 'GDUTWalk'
$project=Join-Path $root 'GDUTWalk.uproject'
foreach($piece in @('walk')+(0..11)){
    if(!(Test-Path -LiteralPath "$root\Content\Cycles\$piece.bin")){
        throw 'Missing rider assets. Run npm ci and node tools/bake_cycles.mjs from the project root.'
    }
}
$cache=if($env:GDUT_UE_CACHE){[IO.Path]::GetFullPath($env:GDUT_UE_CACHE)}else{Join-Path $PSScriptRoot 'cache'}
$env:DOTNET_CLI_HOME="$cache\dotnet"
$env:NUGET_PACKAGES="$cache\nuget"
$env:DOTNET_CLI_TELEMETRY_OPTOUT="1"
$env:DOTNET_NOLOGO="1"
& "$EngineRoot\Engine\Build\BatchFiles\Build.bat" GDUTWalkEditor Win64 Development "-Project=$project" -NoEngineChanges -NoHotReloadFromIDE "-Log=$cache\GDUT-Compile.log"
if($LASTEXITCODE){throw 'Unreal C++ build failed. Check MSVC, Windows SDK, .NET Framework SDK and the build log.'}
