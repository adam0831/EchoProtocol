param([switch]$SetCurrentMap)

$ErrorActionPreference='Stop'
$project='D:/Projects/Faultline'
$engine='C:/Program Files/Epic Games/UE_5.8/Engine'
$mapName='L_EchoProtocol_Mansion_Landscape'
$map="/Game/Maps/$mapName"
$config=Join-Path $project 'Config/DefaultEngine.ini'
$report=Join-Path $project 'AI/test_runs/mansion_windows_default_map.md'
if(!(Test-Path -LiteralPath "$project/Content/Maps/$mapName.umap")){throw 'The current mansion map could not be found.'}

if($SetCurrentMap){
    $before=[IO.File]::ReadAllText($config)
    $current=$before
    foreach($key in @('GameDefaultMap','EditorStartupMap')){
        $row="(?m)^${key}=.*?(?=\r?$)"
        if([regex]::Matches($current,$row).Count -ne 1){throw "Expected one $key entry."}
        $current=[regex]::Replace($current,$row,"$key=$map.$mapName")
    }
    if($before -ne $current){
        $backup=Join-Path $project 'AI/backups/mansion-default-start'
        New-Item -ItemType Directory -Force -Path $backup | Out-Null
        if(!(Test-Path -LiteralPath "$backup/DefaultEngine.ini")){
            Copy-Item -LiteralPath $config -Destination "$backup/DefaultEngine.ini"
        }
        [IO.File]::WriteAllText("$config.next",$current,[Text.UTF8Encoding]::new($false))
        Move-Item -LiteralPath "$config.next" -Destination $config -Force
    }
}

& "$engine/Build/BatchFiles/Build.bat" FaultlineEditor Win64 Development "$project/Faultline.uproject" -WaitMutex -NoHotReload
if($LASTEXITCODE){throw 'The Windows build failed.'}

$lines=[System.Collections.Generic.List[string]]::new()
@(
    '# Default Windows launch',
    '',
    'Each test starts Faultline in game mode without supplying a map name. Pass requires the current mansion, its traversal mode and the player character in the loaded world.',
    '',
    '| Run | Result | Current mansion | Player character |',
    '|---:|---|---|---|'
) | ForEach-Object {$lines.Add($_)}
for($i=1; $i -le 5; $i++){
    $run='{0:D2}' -f $i
    $log="$project/Saved/Logs/mansion-default-map-$run.log"
    $arguments='"{0}/Faultline.uproject" -game -nullrhi -nosound -unattended -nosplash -NoLiveCoding -BENCHMARK -FPS=30 -Seconds=7 -ExecCmds="GetAll EchoTraversalCharacter CapsuleComponent" -abslog="{1}"' -f $project,$log
    $process=Start-Process -FilePath "$engine/Binaries/Win64/UnrealEditor.exe" -ArgumentList $arguments -WindowStyle Hidden -PassThru
    if(!$process.WaitForExit(75000)){
        Stop-Process -Id $process.Id
        throw "Default launch $run timed out. See $log"
    }
    $result=Get-Content -LiteralPath $log -Raw
    $mapLoaded=$result.Contains("Load map complete $map") -and $result.Contains("Bringing World $map.")
    $mode=$result.Contains("Game class is 'EchoTraversalMode'")
    $pawn=$result -match 'PersistentLevel\.EchoTraversalCharacter_\d+'
    $passed=$process.ExitCode -eq 0 -and $mapLoaded -and $mode -and $pawn
    $status=if($passed){'PASS'}else{'FAIL'}
    $lines.Add("| $run | $status | $mapLoaded | $pawn |")
    $lines | Set-Content -LiteralPath $report -Encoding utf8
    if(!$passed){throw "Default launch $run failed. See $log"}
}
$lines
