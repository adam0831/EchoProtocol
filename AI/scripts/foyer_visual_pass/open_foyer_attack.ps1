$ErrorActionPreference = 'Stop'
$root = 'D:/Projects/Faultline'
$engine = 'C:/Program Files/Epic Games/UE_5.8/Engine'
$editor = "$engine/Binaries/Win64/UnrealEditor.exe"
$report = "$root/AI/test_runs/foyer_visual_attack.md"
$rows = @('# Standalone Windows Attack launch', '', 'A new DirectX 12 game process was started for each run at 1920 × 1080. The last 240 frames of each stationary Attack-start capture were measured with frame limiting and VSync off.',
    '', '| Run | Attack reached | Missing material usage | Shadow overflows | P95 frame time |', '|---:|---|---:|---:|---:|')

& "$engine/Build/BatchFiles/Build.bat" FaultlineEditor Win64 Development "$root/Faultline.uproject" -WaitMutex -NoHotReload | Out-Host
if($LASTEXITCODE){throw 'Windows compile failed.'}

function Measure-AttackFrameTime([DateTime]$Started) {
    $capture = Get-ChildItem -LiteralPath "$root/Saved/Profiling/CSV" -File -Filter '*.csv' -ErrorAction SilentlyContinue |
        Where-Object {$_.LastWriteTime -ge $Started} | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if(!$capture){return}
    try {
        $data = @(Get-Content -LiteralPath $capture.FullName)
    } catch [System.IO.IOException] {
        return
    }
    if($data.Count -lt 470){return}
    $columns = $data[0].Split(',')
    $index = [array]::IndexOf($columns, 'FrameTime')
    if($index -lt 0){throw "CSV has no FrameTime column. $($capture.FullName)"}
    $values = foreach($line in $data | Select-Object -Skip 1){
        if($line -match '^(EVENTS|\[HasHeaderRowAtEnd\])'){break}
        $cells = $line.Split(',')
        $value = 0.0
        if($cells.Count -gt $index -and [double]::TryParse($cells[$index], [Globalization.NumberStyles]::Float,
           [Globalization.CultureInfo]::InvariantCulture, [ref]$value) -and $value -gt 0){$value}
    }
    if($values.Count -lt 470){return}
    $sorted = @($values | Select-Object -Last 240 | Sort-Object)
    [Math]::Round($sorted[[int][Math]::Ceiling(.95*$sorted.Count)-1], 2)
}

function Start-Attack([string]$Log, [bool]$Visible) {
    $render = if($Visible){''}else{'-RenderOffscreen -unattended -csvGpuStats -csvCompression=0 -ExecCmds="t.MaxFPS 0,r.VSync 0,CSVProfile frames=480"'}
    $arguments = '"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -game -windowed -ResX=1920 -ResY=1080 -d3d12 -NoSplash -NoLiveCoding -EchoStartAttack {1} -abslog="{2}"' -f $root,$render,$Log
    $started = Get-Date
    $windowStyle = if($Visible){'Normal'}else{'Hidden'}
    $game = Start-Process -FilePath $editor -ArgumentList $arguments -WindowStyle $windowStyle -PassThru
    try {
        $deadline = $started.AddSeconds(80)
        while ((Get-Date) -lt $deadline) {
            $game.Refresh()
            if ($game.HasExited) { throw "The game exited before Attack. $Log" }
            $file = Get-Item -LiteralPath $Log -ErrorAction SilentlyContinue
            if($file -and $file.LastWriteTime -ge $started -and
               (Select-String -LiteralPath $Log -SimpleMatch 'Echo Attack ready at the front entrance.' -Quiet) -and
               (!$Visible -or $game.MainWindowHandle -ne 0)){
                $timing = if(!$Visible){Measure-AttackFrameTime $started}
                if(!$Visible -and $null -eq $timing){
                    Start-Sleep -Milliseconds 460
                    continue
                }
                if($Visible){Start-Sleep -Seconds 4}
                $game.Refresh()
                if($game.HasExited){throw "The game closed just after deploying. $Log"}
                $badMaterials = @(Select-String -LiteralPath $Log -Pattern 'LogMaterial: Warning:.*missing usage flag')
                $badShadows = @(Select-String -LiteralPath $Log -Pattern '\[VSM\].*overflow')
                return [pscustomobject]@{ Game=$game; Window=$game.MainWindowTitle; Materials=$badMaterials.Count; Shadows=$badShadows.Count; P95=$timing }
            }
            Start-Sleep -Milliseconds 460
        }
        throw "The game did not report a successful Attack start. $Log"
    } catch {
        if(!$Visible -and !$game.HasExited){Stop-Process -Id $game.Id}
        throw
    }
}

$rows | Set-Content -LiteralPath $report -Encoding utf8NoBOM
for($run = 1; $run -le 5; $run++){
    $log = "$root/Saved/Logs/foyer_attack_standalone_$run.log"
    $result = Start-Attack $log $false
    try {
        $rows += "| $run | Yes | $($result.Materials) | $($result.Shadows) | $($result.P95) ms |"
        $rows | Set-Content -LiteralPath $report -Encoding utf8NoBOM
        if($result.Materials -or $result.Shadows){throw "Standalone renderer reported a warning. $log"}
        & "$PSScriptRoot/foyer_live_checklist.ps1" -Stage attack -Runs $run | Out-Null
    } finally {
        $process = $result.Game
        if(!$process.HasExited){
            if(!$process.CloseMainWindow() -or !$process.WaitForExit(3000)){Stop-Process -Id $process.Id}
        }
    }
}

$live = Start-Attack "$root/Saved/Logs/foyer_attack_live.log" $true
$rows += @('', "Windows game opened in Attack at the front entrance. PID $($live.Game.Id).", '', 'Five checks passed.')
$rows | Set-Content -LiteralPath $report -Encoding utf8NoBOM
& "$PSScriptRoot/foyer_live_checklist.ps1" -Stage done -Runs 5 | Out-Null
$rows
$live | Select-Object Window,Materials,Shadows
