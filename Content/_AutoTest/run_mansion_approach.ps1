param(
    [Parameter(Mandatory)][ValidateSet('ditch','service')][string]$Stage,
    [switch]$TestOnly
)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$engine='C:/Program Files/Epic Games/UE_5.8/Engine'
$editor="$engine/Binaries/Win64/UnrealEditor.exe"
$map='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
$py='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$check="$root/AI/scripts/mansion_live_checklist.py"
$task=if($Stage -eq 'ditch'){'ditch_crossing'}else{'service_door'}
$title=if($Stage -eq 'ditch'){'Ditch and water outlet'}else{'Service door and approach'}

function Start-EditorCheck([string]$argsLine,[string]$log){
    $p=Start-Process -FilePath $editor -ArgumentList $argsLine -WindowStyle Hidden -PassThru
    if(!$p.WaitForExit(105000)){
        Stop-Process -Id $p.Id
        throw "Unreal timed out. See $log"
    }
    if($p.ExitCode -ne 0){throw "Unreal exit code $($p.ExitCode). See $log"}
}

if(!$TestOnly){
    $installLog="$root/Saved/Logs/Mansion-Approach-$Stage-Install.log"
    $script="$root/AI/scripts/fit_mansion_$task.py"
    $line='"{0}/Faultline.uproject" {1} -nullrhi -unattended -NoLiveCoding -nosplash -ExecCmds="py {2}" -abslog="{3}"' -f $root,$map,$script,$installLog
    Start-EditorCheck $line $installLog
    if(!(Select-String -LiteralPath $installLog -SimpleMatch 'Saved fitted' -Quiet)){
        rg -n -C 7 'LogPython: Error' $installLog | Select-Object -Last 20
        throw "Fit failed. See $installLog"
    }
    & "$engine/Build/BatchFiles/Build.bat" FaultlineEditor Win64 Development "$root/Faultline.uproject" -WaitMutex -NoHotReload
    if($LASTEXITCODE -ne 0){throw 'Windows compile failed'}
}

$report="$root/AI/test_runs/mansion_$task.md"
$rows=[Collections.Generic.List[string]]::new()
$rows.Add("# $title Windows checks")
$rows.Add('')
$rows.Add('Each run starts a fresh Windows editor, checks the fitted components and walks the real player along the affected route.')
$rows.Add('')
$rows.Add('| Run | Result | Waypoints reached | Finding |')
$rows.Add('| ---: | --- | ---: | --- |')
foreach($i in 1..5){
    $num=$i.ToString('00')
    $log="$root/Saved/Logs/Mansion-Approach-$Stage-$num.log"
    $receipt='{0}/AI/test_runs/mansion_{1}_{2}.json' -f $root,$task,$num
    $line='"{0}/Faultline.uproject" {1} -nullrhi -unattended -NoLiveCoding -nosplash -DitchCheck={2} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_{3}.py" -abslog="{4}"' -f $root,$map,$num,$task,$log
    $started=Get-Date
    Start-EditorCheck $line $log
    if(!(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $started){
        rg -n -C 8 'LogPython: Error' $log | Select-Object -Last 18
        throw "No fresh test result. See $log"
    }
    $result=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    $finding=if(!$result.passed){(([string]$result.error -split '\r?\n'|Where-Object {$_}|Select-Object -Last 1) -replace '\|','/')}
            elseif($Stage -eq 'ditch'){"$($result.bed_probes) bed, $($result.cradle_probes) supports and $($result.pipe_probes) open bore checks."}
            else{"Measured $($result.door_clear_cm) cm open at the frame and passed both door states."}
    $status=if($result.passed){'PASS'}else{'FAIL'}
    $row="| $num | $status | $($result.reached.Count) | $finding |"
    $rows.Add($row)
    $rows | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output $row
    if(!$result.passed){throw "Fix this run and restart the count. See $log"}
    & $py $check --checks-passed $i | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Live checklist update failed'}
}
