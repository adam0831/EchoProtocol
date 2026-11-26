param([Parameter(Mandatory)][ValidateSet('lawn','garden','hills')][string]$Stage)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$py='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$report="$root/AI/test_runs/mansion_paint_$Stage.md"
$rows=@(
    "# $Stage paint Windows tests",
    '',
    'Each run reopens the saved Unreal map, reads the actual six Landscape weightmaps, checks the tint parameters and terrain, then walks the affected area with the real player.',
    '',
    '| Run | Result | Paint samples per layer | Waypoints reached | Finding |',
    '| ---: | --- | ---: | ---: | --- |'
)
for($i=1;$i -le 5;$i++){
    $index=$i.ToString('00')
    $log="$root/Saved/Logs/Mansion-Paint-$Stage-$index.log"
    $receipt="$root/AI/test_runs/mansion_paint_${Stage}_$index.json"
    $argsLine='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -nullrhi -unattended -nosplash -NoLiveCoding -EstatePaintStage={1} -EstatePaintRun={2} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_ground_finish.py" -abslog="{3}"' -f $root,$Stage,$index,$log
    $start=Get-Date
    $work=Start-Process $editor -ArgumentList $argsLine -WindowStyle Hidden -PassThru
    if(!$work.WaitForExit(110000)){Stop-Process -Id $work.Id;throw "Test timed out. $log"}
    if($work.ExitCode -ne 0 -or !(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $start){
        rg 'GroundPaintQA|LogPython: Error' $log | Select-Object -Last 13
        throw "No fresh receipt. $log"
    }
    $result=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    $finding=if($result.passed){
        'Saved materials, coverage, terrain and first-person route passed.'
    }else{
        (($result.error -split '\r?\n' | Where-Object {$_} | Select-Object -Last 1) -replace '\|','/')
    }
    $status=if($result.passed){'PASS'}else{'FAIL'}
    $row="| $index | $status | $($result.surface.vertices_per_layer) | $($result.reached.Count) | $finding |"
    $rows+=$row
    $rows | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output $row
    if(!$result.passed){throw "Fix the finding and restart the five runs. $log"}
    & $py "$root/AI/scripts/mansion_live_checklist.py" --checks-passed $i | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Live checklist update failed'}
}
