param([Parameter(Mandatory)][ValidatePattern('^[a-z0-9_]+\.py$')][string]$Script,
      [Parameter(Mandatory)][string]$Success,
      [string]$ExtraArgs='')

$ErrorActionPreference='Stop'
$root='D:/Projects/Faultline'
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$target="$root/Content/_AutoTest/$Script"
$log="$root/Saved/Logs/$([IO.Path]::GetFileNameWithoutExtension($Script)).log"
Copy-Item -LiteralPath "$PSScriptRoot/$Script" -Destination $target -Force
$arguments='"{0}/Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -nullrhi -unattended -NoSplash -NoLiveCoding -NoSound {3} -ExecCmds="py {1}" -abslog="{2}"' -f $root,$target,$log,$ExtraArgs
$job=Start-Process -FilePath $editor -ArgumentList $arguments -WindowStyle Hidden -PassThru
if(!$job.WaitForExit(190000)){Stop-Process -Id $job.Id; throw "Timed out in $log"}
if($job.ExitCode -or !(Select-String -LiteralPath $log -SimpleMatch $Success -Quiet)){
    Select-String -LiteralPath $log -Pattern 'LogPython: Error: Traceback' -Context 0,10
    throw "The edit did not complete. $log"
}
Select-String -LiteralPath $log -SimpleMatch $Success | Select-Object -Last 1
