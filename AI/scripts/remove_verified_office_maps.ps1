$ErrorActionPreference='Stop'
$project='D:/Projects/Faultline'
$ai=Join-Path $project 'AI'
$proof=@(Get-Content -LiteralPath (Join-Path $ai 'mansion_removal_preflight.json') -Raw | ConvertFrom-Json)
if($proof.Count -ne 2){throw 'Unreal must identify both quarantined maps'}
$vault=(Resolve-Path -LiteralPath "$project/Content/_ToDelete/FacilityRetirement").Path
$backup=Get-Content -LiteralPath (Join-Path $ai 'mansion_phase3_backup.json') -Raw | ConvertFrom-Json
$index=Import-Csv -LiteralPath (Join-Path $backup.BackupRoot 'sha256.csv')
$targets=@()
foreach($name in 'L_EchoProtocol_Operations','L_EchoProtocol_Facility'){
    $matches=@($proof | Where-Object old -eq "/Game/Maps/$name")
    if($matches.Count -ne 1){throw "Unexpected matching package count for $name"}
    $item=$matches[0]
    if($item.asset_references.Count -ne 0 -or $item.runtime_references.Count -ne 0){throw "Remaining references to $name"}
    $resolved=(Resolve-Path -LiteralPath $item.file).Path
    if($resolved -ne (Join-Path $vault "$name.umap")){throw "Unexpected removal path: $resolved"}
    if((Get-FileHash -LiteralPath $resolved -Algorithm SHA256).Hash -ne $item.sha256){throw "Quarantined file changed: $name"}
    $backupRelative="Content\Maps\$name.umap"
    $expected=@($index | Where-Object Path -eq $backupRelative)
    $copy=Join-Path $backup.ProjectCopy $backupRelative
    if($expected.Count -ne 1 -or (Get-FileHash -LiteralPath $copy -Algorithm SHA256).Hash -ne $expected[0].SHA256){throw "Invalid restore copy: $name"}
    $targets += $resolved
}
foreach($target in $targets){
    Remove-Item -LiteralPath $target
    if(Test-Path -LiteralPath $target){throw "Could not remove $target"}
    Write-Output "Removed verified old map: $target"
}
$receipt=Join-Path $ai 'mansion_retired_facility.json'
$changes=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
foreach($row in $changes.entries){
    $row.action='DELETED'
    $row.reason='Removed the exact quarantined file after a fresh Unreal reference check and backup hash verification'
}
$changes | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $receipt -Encoding utf8NoBOM
