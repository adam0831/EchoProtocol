param([ValidateSet('access','rooms','furnish','review')][string]$Stage,[switch]$TestsOnly)
$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$runtime=Get-AppxPackage '*CodexPrimaryRuntime*' | Sort-Object Version -Descending | Select-Object -First 1
$python=Join-Path $runtime.InstallLocation 'dependencies/python/python.exe'
New-Item -ItemType Directory -Force "$root/AI/backups/mansion-upstairs-20261120/$Stage" | Out-Null
Copy-Item -LiteralPath "$root/Content/Maps/L_EchoProtocol_Mansion_Landscape.umap" -Destination "$root/AI/backups/mansion-upstairs-20261120/$Stage/landscape.umap"
Copy-Item -LiteralPath "$PSScriptRoot/install_mansion_upstairs.py","$PSScriptRoot/capture_mansion_upstairs.py" -Destination "$root/AI/scripts"
Copy-Item -LiteralPath "$PSScriptRoot/verify_mansion_upstairs.py" -Destination "$root/Content/_AutoTest"
function RunUpper([string]$Job,[switch]$Render){
 $script=if($Job -eq 'test'){"$root/Content/_AutoTest/verify_mansion_upstairs.py"}else{"$root/AI/scripts/${Job}_mansion_upstairs.py"}
 $rhi=if($Render){'-d3d12 -RenderOffscreen'}else{'-nullrhi'}
 $log="$root/Saved/Logs/Upper-$Stage-$Job.log"
 $line='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape {1} -unattended -NoLiveCoding -UpperStage={2} -ExecCmds="py {3}" -abslog="{4}"' -f $root,$rhi,$Stage,$script,$log
 $p=Start-Process -FilePath $editor -ArgumentList $line -WindowStyle Hidden -PassThru
 if(!$p.WaitForExit(280000)){Stop-Process -Id $p.Id;throw "Timeout: $log"}
 if($p.ExitCode -ne 0){throw "Unreal process failed: $log"}
 if($Job -eq 'install'){
   if(!(Select-String -LiteralPath $log -SimpleMatch "[UpperInstall] Saved $Stage" -Quiet)){rg 'Error:|Traceback' $log;throw 'Install failed'}
 }elseif($Job -eq 'test'){
   $r=Get-Content -LiteralPath "$root/AI/test_runs/upper_$Stage.json" -Raw | ConvertFrom-Json
   if(!$r.passed -or $r.runs.Count -ne 5){Write-Output $r.error;throw 'Five tests failed; fix and restart from zero'}
   Get-Content -LiteralPath "$root/AI/test_runs/upper_$Stage.md" -Tail 7
 }
}
if(!$TestsOnly -and $Stage -ne 'review'){RunUpper install}
& 'C:/Program Files/Epic Games/UE_5.8/Engine/Build/BatchFiles/Build.bat' FaultlineEditor Win64 Development "$root/Faultline.uproject" -WaitMutex -NoHotReload
if($LASTEXITCODE){throw 'Compile failed'}
if(!$TestsOnly){RunUpper capture -Render}
RunUpper test
