param(
    [Parameter(Mandatory)][ValidateSet('helipad','storm','hills')][string]$Stage
)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$python='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$checklist="$root/AI/scripts/mansion_live_checklist.py"
$report="$root/AI/test_runs/mansion_outer_$Stage.md"
$rows=@(
    "# Estate $Stage Windows checks",
    '',
    'Every row is a fresh Unreal process. It runs the whole-estate ground audit, then checks and walks the specific area with the real first-person character.',
    '',
    '| Run | Result | Local collision probes | Waypoints reached | Finding |',
    '| ---: | --- | ---: | ---: | --- |'
)
for($i=1; $i -le 5; $i++){
    $num=$i.ToString('00')
    $log="$root/Saved/Logs/Mansion-Outer-$Stage-$num.log"
    $receipt="$root/AI/test_runs/mansion_outer_${Stage}_$num.json"
    $argsLine='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -nullrhi -unattended -nosplash -NoLiveCoding -OuterStage={1} -OuterRun={2} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_outer_grounds.py" -abslog="{3}"' -f $root,$Stage,$num,$log
    $started=Get-Date
    $process=Start-Process -FilePath $editor -ArgumentList $argsLine -WindowStyle Hidden -PassThru
    if(!$process.WaitForExit(120000)){
        Stop-Process -Id $process.Id
        throw "Playtest timed out. $log"
    }
    if($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $started){
        rg 'LogPython: Error|OuterGroundQA' $log | Select-Object -Last 12
        throw "Could not verify a fresh receipt. $log"
    }
    $result=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    $finding=if($result.passed){
        switch($Stage){
            'helipad' {"$($result.level_ground_samples) level ground samples. Walked from the terrace to the pad and around it."}
            'storm' {"Walked both ways in the upper cut. Downstream grade, pipe clearance and footpath passed."}
            'hills' {"$($result.outer_grade_samples) radial grade checks. Walked the foothills and checked the horizon."}
        }
    }else{
        (($result.error -split '\r?\n' | Where-Object {$_} | Select-Object -Last 1) -replace '\|','/')
    }
    $status=if($result.passed){'PASS'}else{'FAIL'}
    $row="| $num | $status | $($result.probes) | $($result.reached.Count) | $finding |"
    $rows += $row
    $rows | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output $row
    if(!$result.passed){throw "Resolve the finding and restart the sequence. $log"}
    & $python $checklist --checks-passed $i | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Live checklist update failed'}
}
