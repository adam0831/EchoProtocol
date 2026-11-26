param(
    [Parameter(Mandatory)][ValidateSet('drain','stair','garden')][string]$Stage,
    [switch]$Smoke
)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$python='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$checklist="$root/AI/scripts/mansion_live_checklist.py"
$report="$root/AI/test_runs/mansion_checkpoint_$Stage.md"
$count=if($Smoke){1}else{5}
$rows=@(
    "# Mansion $Stage Windows checks",
    '',
    'Each test starts a new Unreal editor process on the saved landscape map and uses the real first-person player.',
    '',
    '| Run | Result | Collision probes | Waypoints reached | Finding |',
    '| ---: | --- | ---: | ---: | --- |'
)
for($i=1; $i -le $count; $i++){
    $num=if($Smoke){'00'}else{$i.ToString('00')}
    $log="$root/Saved/Logs/Mansion-Joined-$Stage-$num.log"
    $receipt="$root/AI/test_runs/mansion_checkpoint_${Stage}_$num.json"
    $argsLine='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -nullrhi -unattended -nosplash -NoLiveCoding -EstateCheckpoint={1} -EstateRun={2} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_checkpoint.py" -abslog="{3}"' -f $root,$Stage,$num,$log
    $started=Get-Date
    $process=Start-Process -FilePath $editor -ArgumentList $argsLine -WindowStyle Hidden -PassThru
    if(!$process.WaitForExit(95000)){
        Stop-Process -Id $process.Id
        throw "Windows playtest timed out. $log"
    }
    if($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $started){
        rg 'LogPython: Error|MansionCheckpointQA' $log | Select-Object -Last 16
        throw "No fresh test receipt. $log"
    }
    $result=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    $finding=if($result.passed){
        switch($Stage){
            'drain' {'Walked from inside the basement into the outdoor ditch and back. Footpath and water bore checked.'}
            'stair' {'Climbed and descended both flights, including the turn and the ground-level exit.'}
            'garden' {'Measured the terrace grade, pool pad and outer shoulders, then walked the ground between them.'}
        }
    }else{
        (($result.error -split '\r?\n' | Where-Object {$_} | Select-Object -Last 1) -replace '\|','/')
    }
    $status=if($result.passed){'PASS'}else{'FAIL'}
    $row="| $num | $status | $($result.probes) | $($result.reached.Count) | $finding |"
    $rows += $row
    if(!$Smoke){$rows | Set-Content -LiteralPath $report -Encoding UTF8}
    Write-Output $row
    if(!$result.passed){throw "Fix the finding and restart the sequence. $log"}
    if(!$Smoke){
        & $python $checklist --checks-passed $i | Out-Null
        if($LASTEXITCODE -ne 0){throw 'Live checklist update failed'}
    }
}
