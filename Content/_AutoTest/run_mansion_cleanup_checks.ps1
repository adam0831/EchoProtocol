param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('staged', 'deleted')]
    [string]$State
)

$ErrorActionPreference = 'Stop'
$project = 'D:/Projects/Faultline'
$map = '/Game/Maps/L_EchoProtocol_Operations'
$engine = 'C:/Program Files/Epic Games/UE_5.8'
$editor = "$engine/Engine/Binaries/Win64/UnrealEditor.exe"
$script = Join-Path $PSScriptRoot 'verify_mansion_cleanup.py'
$report = "$project/AI/test_runs/mansion_cleanup_$State.md"
$testLog = "$project/Saved/Logs"
$rows = [Collections.Generic.List[string]]::new()
$rows.Add("# Mansion cleanup verification, $State")
$rows.Add('')
$rows.Add('Each run starts a fresh Unreal process. The checks cover package references, the preserved spawn, capsule size, gravity, walking, crouch, jumping and landing. The mansion has its own future route coverage.')
$rows.Add('')
$rows.Add('| Run | Result | Packages checked | Live dependencies | Walk cm | Jump cm | Finding or fix |')
$rows.Add('| ---: | --- | ---: | ---: | ---: | ---: | --- |')

for ($run = 1; $run -le 5; $run++) {
    $number = $run.ToString('00')
    $log = "$testLog/MansionCleanup-$State-$number.log"
    $result = "$project/AI/test_runs/mansion_cleanup_${State}_$number.json"
    $started = Get-Date
    $line = '"{0}/Faultline.uproject" {1} -nullrhi -unattended -nosplash -NoLiveCoding -MansionCleanupState={2} -MansionCleanupRun={3} -ExecCmds="py {4}" -abslog="{5}"' -f $project,$map,$State,$run,$script,$log
    $process = Start-Process -FilePath $editor -ArgumentList $line -WindowStyle Hidden -PassThru
    if (!$process.WaitForExit(42000)) {
        Stop-Process -Id $process.Id
        $rows.Add("| $run | FAIL | | | | | Unreal did not finish within 42 seconds. |")
        $rows | Set-Content -LiteralPath $report -Encoding UTF8
        throw "Cleanup run $run timed out. See $log"
    }
    if (!(Test-Path -LiteralPath $result) -or (Get-Item -LiteralPath $result).LastWriteTime -lt $started) {
        $rows.Add("| $run | FAIL | | | | | Current process produced no verification result. |")
        $rows | Set-Content -LiteralPath $report -Encoding UTF8
        throw "Cleanup run $run produced no result. See $log"
    }
    $record = Get-Content -LiteralPath $result -Raw | ConvertFrom-Json
    $passed = $process.ExitCode -eq 0 -and $record.passed -and $record.run -eq $run -and $record.stage -eq $State
    $status = if ($passed) { 'PASS' } else { 'FAIL' }
    $finding = if ($passed) { 'All scoped checks passed.' } else { ([string]$record.failure -replace '\|','/').Trim() }
    $rows.Add("| $run | $status | $($record.quarantine_candidates) | $($record.playable_dependencies) | $($record.walking_displacement_cm) | $($record.jump_height_cm) | $finding |")
    $rows | Set-Content -LiteralPath $report -Encoding UTF8
    Write-Output "$State run $run $status. $finding"
    if (!$passed) { throw "Fix the failing scenario and restart at run one. See $log" }
}
