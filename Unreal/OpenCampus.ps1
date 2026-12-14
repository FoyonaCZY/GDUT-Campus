[CmdletBinding()]
param([string]$EngineRoot='', [switch]$ImportOnly)
$ErrorActionPreference="Stop"
$root=Join-Path $PSScriptRoot "GDUTWalk"
$project=Join-Path $root 'GDUTWalk.uproject'
if (-not $EngineRoot) {
    $candidates=Get-ChildItem -Path 'D:\Epic Games\UE_*','D:\UE_*','D:\UnrealEngine\UE_*','D:\Epic\UE_*' -Directory -ErrorAction SilentlyContinue |
      Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'Engine\Binaries\Win64\UnrealEditor.exe') } |
      Sort-Object -Property LastWriteTime -Descending
    if (-not $candidates) { throw "Unreal Editor not found on D:. Install UE5 with Templates and Feature Packs, or specify -EngineRoot." }
    $EngineRoot=($candidates | Select-Object -First 1).FullName
}
$editor=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
$cmdEditor=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$version=Get-Content -Raw -LiteralPath (Join-Path $EngineRoot 'Engine\Build\Build.version') | ConvertFrom-Json
if($version.MajorVersion -ne 5) {throw 'UE 5.x required.'}
$cache=if($env:GDUT_UE_CACHE){[IO.Path]::GetFullPath($env:GDUT_UE_CACHE)}else{Join-Path $PSScriptRoot 'cache'}
foreach($key in @('DDC','Zen','Temp','Shaders')) {New-Item -ItemType Directory -Force -Path (Join-Path $cache $key) | Out-Null}
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',(Join-Path $cache 'DDC'),'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',(Join-Path $cache 'Zen'),'Process')
$env:TEMP=Join-Path $cache 'Temp'
$env:TMP=$env:TEMP
$env:CUDA_CACHE_PATH=Join-Path $cache 'CUDA'
& (Join-Path $PSScriptRoot 'CompileWalking.ps1') -EngineRoot $EngineRoot
$map=Join-Path $root 'Content\GDUT\Campus.umap'
$report=Join-Path $root 'Saved\GDUT-import.json'
$ini=Join-Path $root 'Config\DefaultEngine.ini'
if(!(Test-Path -LiteralPath $ini)){Copy-Item -LiteralPath ($ini+'.in') -Destination $ini}
$utf8=New-Object Text.UTF8Encoding($false)
if (-not (Test-Path -LiteralPath $map)) {
    $engineVersion="$($version.MajorVersion).$($version.MinorVersion)"
    if($engineVersion -ne '5.9'){Write-Warning 'The generated movement graph and geometry settings were tested with UE 5.9.'}
    $cfg=Get-Content -LiteralPath $project -Raw -Encoding UTF8 | ConvertFrom-Json
    if($cfg.EngineAssociation -ne $engineVersion) {
        $cfg.EngineAssociation=$engineVersion
        [IO.File]::WriteAllText($project,($cfg | ConvertTo-Json -Depth 8),$utf8)
    }
    & (Join-Path $PSScriptRoot 'PrepareWalking.ps1') -EngineRoot $EngineRoot
    # Creating UE material graphs requires a real RHI. Keep this import off screen.
    $script=Join-Path $root 'Tools\ImportCampus.py'
    $argsImport=@(('"{0}"' -f $project),('-ExecutePythonScript="{0}"' -f $script),'-NoSplash','-Unattended','-NoSound','-NoP4','-RenderOffscreen','-NoLiveCoding','-NoAnalytics','-ResX=1280','-ResY=720','-NoSourceControl',('-ZenDataPath="{0}"' -f (Join-Path $cache 'Zen')))
    # Do the high-memory glTF import in its own editor process. The second
    # pass reopens the saved static meshes and builds reusable instances.
    $env:GDUT_MESH_PASS='1'
    try {
        $pre=Start-Process -FilePath $cmdEditor -ArgumentList $argsImport -WorkingDirectory $root -WindowStyle Hidden -PassThru -Wait
        if($pre.ExitCode -ne 0 -or !(Test-Path -LiteralPath $report)) {throw 'The mesh library could not be imported.'}
        $library=Get-Content -Raw -LiteralPath $report -Encoding utf8|ConvertFrom-Json
        if(!$library.completed -or $library.stage -ne 'Library saved' -or $library.mesh_count -lt 1) {
            throw 'Inspect GDUT-import.json for incomplete library assets.'
        }
    } finally {
        Remove-Item Env:GDUT_MESH_PASS -ErrorAction SilentlyContinue
    }
    $p=Start-Process -FilePath $cmdEditor -ArgumentList $argsImport -WorkingDirectory $root -WindowStyle Hidden -PassThru -Wait
    if($p.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $report)){throw "Import failed. Check GDUTWalk\Saved\Logs."}
    $state=Get-Content -Raw -LiteralPath $report -Encoding UTF8 | ConvertFrom-Json
    if(-not $state.completed -or -not (Test-Path -LiteralPath $map)){throw "Import incomplete. See $report"}
    if($state.assigned -ne $state.slots -or $state.surfaces -eq 0 -or $state.boundary_segments -eq 0){throw 'Inspect import report: missing materials or boundary geometry.'}
    $s=[IO.File]::ReadAllText($ini).Replace('/Engine/Maps/Entry','/Game/GDUT/Campus')
    $gm=Get-ChildItem -Path (Join-Path $root 'Content\FirstPerson') -Recurse -File -Filter '*GameMode.uasset' -ErrorAction SilentlyContinue | Select-Object -First 1
    if($gm){
        $path0=$gm.FullName.Substring((Join-Path $root 'Content').Length).Replace('\','/').Replace('.uasset','')
        $mode="/Game$path0.$($gm.BaseName)_C"
        $s=[regex]::Replace($s,'(?m)^GlobalDefaultGameMode=/Game/FirstPerson/[^\r\n]*\r?\n','')
        $s=$s.Replace('GameDefaultMap=/Game/GDUT/Campus',"GameDefaultMap=/Game/GDUT/Campus`nGlobalDefaultGameMode=$mode")
    }
    [IO.File]::WriteAllText($ini,$s,$utf8)
    if(Test-Path -LiteralPath "$root\SourceArt\Closeup.glb"){
        & (Join-Path $PSScriptRoot 'Closeup.ps1') -EngineRoot $EngineRoot
    }
}
if (-not $ImportOnly) {
    Start-Process -FilePath $editor -ArgumentList @(('"{0}"' -f $project),'/Game/GDUT/Campus',('-ZenDataPath="{0}"' -f (Join-Path $cache 'Zen'))) -WorkingDirectory $root
}
