param(
    [Parameter(Mandatory)][ValidateSet('floor','wall','drain','door','stair')][string]$Stage,
    [switch]$TestOnly,
    [int]$Count=5
)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$engine='C:/Program Files/Epic Games/UE_5.8/Engine'
$editor="$engine/Binaries/Win64/UnrealEditor.exe"
$map='/Game/Maps/L_EchoProtocol_Mansion_Basement'
$py='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$check="$root/AI/scripts/mansion_live_checklist.py"

function Invoke-BasementEditor([string]$line,[string]$log) {
    $process=Start-Process -FilePath $editor -ArgumentList $line -WindowStyle Hidden -PassThru
    if(!$process.WaitForExit(100000)){
        Stop-Process -Id $process.Id
        throw "Unreal timed out. See $log"
    }
    if($process.ExitCode -ne 0){throw "Unreal exited with $($process.ExitCode). See $log"}
}

if(!$TestOnly){
    $installLog="$root/Saved/Logs/Mansion-Basement-$Stage-Install.log"
    $install='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion -nullrhi -unattended -nosplash -NoLiveCoding -BasementStage={1} -ExecCmds="py {0}/AI/scripts/install_mansion_basement.py" -abslog="{2}"' -f $root,$Stage,$installLog
    Invoke-BasementEditor $install $installLog
    if(!(Select-String -LiteralPath $installLog -SimpleMatch "[MansionBasement] Saved stage $Stage" -Quiet)){
        rg -n -C 7 'LogPython: Error' $installLog | Select-Object -Last 23
        throw "Install failed. See $installLog"
    }
    & "$engine/Build/BatchFiles/Build.bat" FaultlineEditor Win64 Development "$root/Faultline.uproject" -WaitMutex -NoHotReload
    if($LASTEXITCODE -ne 0){throw 'Windows compile failed'}
}

$report="$root/AI/test_runs/mansion_basement_$Stage.md"
$rows=[Collections.Generic.List[string]]::new()
$rows.Add("# Mansion basement Windows checks · $Stage")
$rows.Add('')
$rows.Add('Each run starts a fresh editor with the 84 cm by 180 cm player. The drain stage walks to E3 and back. The door stage measures the open passage, checks the collision of both closed leaves and walks through the opening both ways.')
$rows.Add('')
$rows.Add('| Run | Result | Ground or stair samples | Wall joint samples | Waypoints reached | Finding |')
$rows.Add('| ---: | --- | ---: | ---: | ---: | --- |')

foreach($i in 1..$Count){
    $num=$i.ToString('00')
    $log="$root/Saved/Logs/Mansion-Basement-$Stage-$num.log"
    $receipt='{0}/AI/test_runs/mansion_basement_{1}_{2}.json' -f $root,$Stage,$num
    $line='"{0}/Faultline.uproject" {1} -nullrhi -unattended -nosplash -NoLiveCoding -BasementStage={2} -BasementRun={3} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_basement.py" -abslog="{4}"' -f $root,$map,$Stage,$num,$log
    $started=Get-Date
    Invoke-BasementEditor $line $log
    if(!(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $started){
        rg -n -C 6 'LogPython: Error' $log | Select-Object -Last 15
        throw "No fresh Unreal receipt. See $log"
    }
    $result=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    $finding=if($result.passed -and $Stage -eq 'door'){"Both leaves block when shut. Open clearance $($result.door_clear_cm) cm. Player passed both ways."}elseif($result.passed){'Scoped collision and walking checks passed.'}else{
        (([string]$result.error -split '\r?\n' | Where-Object {$_} | Select-Object -Last 1) -replace '\|','/')
    }
    $status=if($result.passed){'PASS'}else{'FAIL'}
    $row="| $num | $status | $($result.surface_probes) | $($result.joint_probes) | $($result.reached.Count) | $finding |"
    $rows.Add($row)
    $rows | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output $row
    if(!$result.passed){throw "Fix the $Stage result and restart the run count. See $log"}
    if($Count -eq 5){
        & $py $check --checks-passed $i | Out-Null
        if($LASTEXITCODE -ne 0){throw 'Live checklist update failed'}
    }
}
