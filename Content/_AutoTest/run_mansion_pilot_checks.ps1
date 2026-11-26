param([int]$Start = 1, [int]$Count = 5, [string]$Prefix='Final')
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$map='/Game/Maps/L_EchoProtocol_Mansion_Pilot'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$python='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
$results=[Collections.Generic.List[string]]::new()
$results.Add('# Free mansion pilot Windows checks')
$results.Add('')
$results.Add('Each row launches a fresh editor and walks the real 84 cm by 180 cm player through the door and up and down both stair pairs. It also checks the supplied meshes, the closed leaf, the window and sampled structural joints.')
$results.Add('')
$results.Add('| Run | Result | Joint and tread checks | Door crossings | Stair trips | Finding |')
$results.Add('| ---: | --- | ---: | ---: | ---: | --- |')
$report="$root/AI/test_runs/mansion_pilot_$Prefix.md"

foreach($number in $Start..($Start+$Count-1)){
    $run=$number.ToString('00')
    $log="$root/Saved/Logs/Mansion-Free-Pilot-$Prefix-$run.log"
    $receipt="$root/AI/test_runs/mansion_pilot_$run.json"
    $line='"{0}/Faultline.uproject" {1} -nullrhi -unattended -nosplash -NoLiveCoding -PilotCheck={2} -ExecCmds="py {0}/Content/_AutoTest/verify_mansion_pilot.py" -abslog="{3}"' -f $root,$map,$run,$log
    $started=Get-Date
    $process=Start-Process -FilePath $editor -ArgumentList $line -WindowStyle Hidden -PassThru
    $problem=''
    $result=$null
    if(!$process.WaitForExit(90000)){
        Stop-Process -Id $process.Id
        $problem='Run timed out.'
    } elseif(!(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $started) {
        $problem='No fresh result from Unreal.'
    } else {
        $result=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
        if(!$result.passed -or $process.ExitCode -ne 0){
            $problem=([string]$result.error -split '\r?\n' | Where-Object { $_ } | Select-Object -Last 1) -replace '\|','/'
            if(!$problem){$problem="Unreal exit code $($process.ExitCode)."}
        }
    }
    $answer=if($problem){'FAIL'}else{'PASS'}
    $finding=if($problem){$problem}else{'Unit scale, blocking window and both door states verified.'}
    $results.Add("| $run | $answer | $($result.joints) | $($result.door_passes) | $($result.stairs.Count) | $finding |")
    $results | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output "$run $answer $finding"
    if($problem){throw "Pilot run needs a fix. See $log"}
    if($Count -eq 5){
        & $python "$root/AI/scripts/mansion_live_checklist.py" --checks-passed ($number-$Start+1) | Out-Null
        if($LASTEXITCODE -ne 0){throw 'Checklist update failed'}
    }
}
