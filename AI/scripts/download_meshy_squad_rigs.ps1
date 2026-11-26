$ErrorActionPreference='Stop'
$env:Path='C:/Users/adam/AppData/Local/Programs/MeshyTools/runtime/node-v24.22.3-win-x64;'+$env:Path
$cli='C:/Users/adam/AppData/Local/Programs/MeshyTools/cli/meshy.cmd'
$workspace='D:/Projects/Faultline/AI/meshy'
$rows=Get-Content (Join-Path $PSScriptRoot 'squad_rig_tasks.json') -Raw|ConvertFrom-Json
foreach($row in $rows){
    $dir=Join-Path $workspace "ArmedSquad/$($row.id)"
    New-Item -ItemType Directory -Force -Path $dir|Out-Null
    $meta=Join-Path $PSScriptRoot "squad_rig_$($row.id).local.json"
    if(!(Test-Path $meta)){
        $raw=& $cli rigging get $row.rig_task --format json --no-update-check
        $get=$raw|ConvertFrom-Json
        if(!$get.ok -or $get.result.task.status -ne 'SUCCEEDED'){throw "Rig $($row.id) is not ready"}
        $raw|Set-Content -LiteralPath $meta -Encoding utf8
    }
    foreach($part in @(@{name='Rig';asset='result.rigged_character_glb_url'},@{name='Walk';asset='result.basic_animations.walking_glb_url'})){
        $dest=Join-Path $dir "$($part.name).glb"
        if(Test-Path $dest){continue}
        $response=& $cli download --task-json $meta --asset $part.asset --output $dest --workspace $workspace --format json --no-update-check|ConvertFrom-Json
        if(!$response.ok -or !(Test-Path $dest)){throw "Squad $($row.id) $($part.name) download failed"}
        Write-Output "Downloaded squad $($row.id) $($part.name)"
    }
}
