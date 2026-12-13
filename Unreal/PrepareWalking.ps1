param([Parameter(Mandatory)][string]$EngineRoot)
$ErrorActionPreference='Stop'
$dest=Join-Path $PSScriptRoot 'GDUTWalk\Content'
$first=Join-Path $EngineRoot 'Templates\TP_FirstPersonBP\Content\FirstPerson'
$shared=Join-Path $EngineRoot 'Templates\TemplateResources\High'
# The walking character and Enhanced Input are shared packs in UE 5.9.
# Exclude sample maps, level props and unrelated variants.
foreach ($name in 'FirstPerson','Input','Characters') {
    $p=if ($name -eq 'FirstPerson') {$first} else {Join-Path $shared "$name\Content"}
    if(!(Test-Path -LiteralPath $p)){$p=Join-Path (Split-Path $first -Parent) $name}
    if(!(Test-Path -LiteralPath $p)){throw "Missing $name. Check Unreal Templates and Feature Packs."}
    $out=Join-Path $dest $name
    foreach ($item in Get-ChildItem -LiteralPath $p -Recurse -File -Filter '*.uasset'){
        $target=Join-Path $out $item.FullName.Substring($p.Length+1)
        if (!(Test-Path -LiteralPath $target)) {
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
            Copy-Item -LiteralPath $item.FullName -Destination $target
        }
    }
}
