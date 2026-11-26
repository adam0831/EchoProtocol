param([Parameter(Mandatory)][ValidateSet('drive','walk','helipad')][string]$Stage)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$py='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$report="$root/AI/test_runs/mansion_hardscape_$Stage.md"
$rows=@("# $Stage hardscape Windows tests",'',
    'Every run opens a fresh Unreal process on the saved landscape, checks the fitted surfaces and terrain below them, then walks the affected routes with the actual first-person character.',
    '',
    '| Run | Result | Surface samples | Ground contacts | Edge and seam checks | Waypoints reached | Finding |',
    '| ---: | --- | ---: | ---: | ---: | ---: | --- |')
for($i=1;$i -le 5;$i++){
    $index=$i.ToString('00')
    $log="$root/Saved/Logs/Mansion-Hardscape-$Stage-$index.log"
    $receipt="$root/AI/test_runs/mansion_hardscape_${Stage}_$index.json"
    $argsLine='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -nullrhi -unattended -nosplash -NoLiveCoding -HardscapeStage={1} -HardscapeRun={2} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_hardscape.py" -abslog="{3}"' -f $root,$Stage,$index,$log
    $now=Get-Date
    $work=Start-Process $editor -ArgumentList $argsLine -WindowStyle Hidden -PassThru
    if(!$work.WaitForExit(105000)){Stop-Process -Id $work.Id; throw "Test timed out. $log"}
    if($work.ExitCode -ne 0 -or !(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $now){
        rg 'HardscapeQA|LogPython: Error' $log | Select-Object -Last 12
        throw "Missing fresh test output. $log"
    }
    $r=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    $status=if($r.passed){'PASS'}else{'FAIL'}
    $finding=if($r.passed){'Geometry, approved materials, joins and first-person traversal passed.'}else{
        (($r.error -split '\r?\n' | Where-Object {$_} | Select-Object -Last 1) -replace '\|','/')
    }
    $line="| $index | $status | $($r.surface_probes) | $($r.contact_probes) | $($r.joint_probes) | $($r.reached.Count) | $finding |"
    $rows+=$line
    $rows | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output $line
    if(!$r.passed){throw "Correct the finding and restart the five runs. $log"}
    & $py "$root/AI/scripts/mansion_live_checklist.py" --checks-passed $i | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Live checklist update failed'}
}
