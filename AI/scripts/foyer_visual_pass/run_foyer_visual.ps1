param([Parameter(Mandatory)][ValidateSet('baseline','materials','shadows','lighting','frames','glare','attack')][string]$Stage)

$ErrorActionPreference = 'Stop'
$root = 'D:/Projects/Faultline'
$editor = 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$script = "$root/Content/_AutoTest/verify_foyer_visual.py"
$log = "$root/Saved/Logs/foyer_visual_$Stage.log"
$receipt = "$root/AI/test_runs/foyer_visual_$Stage.json"
$progress = "$root/AI/test_runs/foyer_visual_$Stage.progress"
$report = "$root/AI/test_runs/foyer_visual_$Stage.md"
$lines = @("# Foyer Windows graphics checks: $Stage",'', 'Five fresh play sessions on the current saved map using the DirectX 12 renderer. Each session deploys into Attack, checks two guards, and renders four fixed player views. The doorframe check also traces the player capsule through both openings and measures the heads and jambs.', '', '| Run | Views rendered | Guards | Doorway traces |', '|---:|---:|---:|---:|')
$lines | Set-Content -LiteralPath $report -Encoding utf8NoBOM
Copy-Item -LiteralPath "$PSScriptRoot/verify_foyer_visual.py" -Destination $script -Force
$argsLine = '"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -d3d12 -RenderOffscreen -windowed -ResX=1920 -ResY=1080 -unattended -NoSplash -NoLiveCoding -UseFixedTimeStep -FPS=60 -FoyerVisual={1} -ExecCmds="py {2}" -abslog="{3}"' -f $root,$Stage,$script,$log
$began = Get-Date
$process = Start-Process -FilePath $editor -ArgumentList $argsLine -WindowStyle Hidden -PassThru
$reported = 0
while(!$process.WaitForExit(2700)){
    if((Get-Date) -gt $began.AddSeconds(170)){
        Stop-Process -Id $process.Id
        throw "$Stage rendered check took too long. $log"
    }
    $signal = Get-Item -LiteralPath $progress -ErrorAction SilentlyContinue
    if($signal -and $signal.LastWriteTime -ge $began){
        $count = [int](Get-Content -LiteralPath $progress -Raw)
        if($count -gt $reported){
            & "$PSScriptRoot/foyer_live_checklist.ps1" -Stage $Stage -Runs $count | Out-Null
            $reported = $count
        }
    }
}
if($process.ExitCode -or !(Test-Path -LiteralPath $receipt) -or (Get-Item -LiteralPath $receipt).LastWriteTime -lt $began){
    throw "$Stage did not create fresh test results. $log"
}
$result = Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
foreach($row in $result.runs){
    $lines += "| $($row.run) | $($row.views.Count) | $($row.guards) | $($row.doorway_checks) |"
}
$materialWarnings = @(Select-String -LiteralPath $log -Pattern 'LogMaterial: Warning:.*missing usage flag')
$shadowWarnings = @(Select-String -LiteralPath $log -Pattern '\[VSM\].*(overflow|Overflow)')
$lines += @('',"Material usage warnings: $($materialWarnings.Count).", "Virtual Shadow Map overflow warnings: $($shadowWarnings.Count).")
$failure = $result.error
if(!$failure -and $result.runs.Count -ne 5){$failure = 'Fewer than five runs completed.'}
if(!$failure -and $Stage -ne 'baseline' -and $materialWarnings.Count){$failure = 'The renderer reported missing material usage.'}
if(!$failure -and $Stage -notin @('baseline','materials') -and $shadowWarnings.Count){$failure = 'The renderer still reported a shadow overflow.'}
if($failure){
    $lines += @('', 'Check failed.', '', $failure)
    $lines | Set-Content -LiteralPath $report -Encoding utf8NoBOM
    throw "$Stage failed. $failure See $log"
}
$lines += @('', 'Five checks passed.')
$lines | Set-Content -LiteralPath $report -Encoding utf8NoBOM
& "$PSScriptRoot/foyer_live_checklist.ps1" -Stage $Stage -Runs 5 | Out-Null
$lines
