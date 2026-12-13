[CmdletBinding()]
param([string]$EngineRoot='D:\Epic Games\UE_5.9',[switch]$ApplyLighting,[switch]$Render)
$ErrorActionPreference='Stop'
$art=Join-Path $PSScriptRoot 'GDUTWalk'
$proj=Join-Path $art 'GDUTWalk.uproject'
$cmdEditor=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$cache=if($env:GDUT_UE_CACHE){[IO.Path]::GetFullPath($env:GDUT_UE_CACHE)}else{Join-Path $PSScriptRoot 'cache'}
foreach($folder in 'Temp','DDC','Zen','CUDA'){New-Item -ItemType Directory -Path (Join-Path $cache $folder) -Force|Out-Null}
$env:TEMP=Join-Path $cache 'Temp'
$env:TMP=$env:TEMP
$env:CUDA_CACHE_PATH=Join-Path $cache 'CUDA'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',(Join-Path $cache 'DDC'),'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',(Join-Path $cache 'Zen'),'Process')
function Invoke-CampusPass([string]$Name,[string]$Result,[string]$Driver){
    $when=Get-Date
    $path=Join-Path $art "Tools\$Name.py"
    $options=@(('"{0}"' -f $proj),('-ExecutePythonScript="{0}"' -f $path),'-NoP4','-Unattended','-NoSplash','-NoSound','-NoLiveCoding','-NoSourceControl',$Driver,('-ZenDataPath="{0}\Zen"' -f $cache))
    $p=Start-Process -FilePath $cmdEditor -WorkingDirectory $art -ArgumentList $options -PassThru -Wait -WindowStyle Hidden
    $file=Get-Item (Join-Path $art "Saved\GDUT-$Result.json")
    $info=Get-Content -LiteralPath $file.FullName -Raw -Encoding utf8 |ConvertFrom-Json
    if($file.LastWriteTime -lt $when -or !$info.completed -or $p.ExitCode -ne 0){throw "See $($file.FullName) and Saved\Logs."}
    Write-Output "$Name OK"
}
if($ApplyLighting){Invoke-CampusPass FinishCampus polish '-RenderOffscreen'}
Invoke-CampusPass VerifyCampus validation '-NullRHI'
if($Render){
    $env:GDUT_COMPARE='1'
    $env:GDUT_PORTALS='1'
    Invoke-CampusPass RenderChecks render '-RenderOffscreen'
}
