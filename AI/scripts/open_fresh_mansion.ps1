param([switch]$UseProjectDefault,[switch]$LandscapeReview,[string]$LogName='Mansion-Fresh-Windows.log',
    [ValidateRange(0,10000)][int]$ProfileFrames=0)
$ErrorActionPreference='Stop'
$project='D:/Projects/Faultline'
if($UseProjectDefault -and $LandscapeReview){throw 'Choose the project start or the Landscape review map'}
$mapName=if($LandscapeReview){'L_EchoProtocol_Mansion_Landscape'}else{'L_EchoProtocol_Mansion'}
$map="/Game/Maps/$mapName"
$editor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$log="$project/Saved/Logs/$LogName"
$mapArg=if($UseProjectDefault){''}else{$map}
$line='"{0}" {1} -game -windowed -ResX=1920 -ResY=1080 -nosplash -NoLiveCoding -abslog="{2}"' -f "$project/Faultline.uproject",$mapArg,$log
if($ProfileFrames -gt 0){
    $line += ' -csvCaptureFrames={0} -csvCompression=0 -csvMetadata="EchoCheckpoint=EastServicePath"' -f $ProfileFrames
}
$started=Get-Date
$game=Start-Process -FilePath $editor -ArgumentList $line -WindowStyle Normal -PassThru
for($attempt=0;$attempt -lt 60;$attempt++){
    Start-Sleep -Milliseconds 500
    $game.Refresh()
    if($game.HasExited){throw "Game closed with exit code $($game.ExitCode). See $log"}
    if($game.MainWindowHandle -eq 0 -or !(Test-Path -LiteralPath $log)){continue}
    if((Get-Item -LiteralPath $log).LastWriteTime -lt $started){continue}
    $newWorld=Select-String -LiteralPath $log -SimpleMatch "Bringing World $map.$mapName up for play" -Quiet
    $realMode=Select-String -LiteralPath $log -SimpleMatch "Game class is 'EchoTraversalMode'" -Quiet
    if($newWorld -and $realMode){
        [pscustomobject]@{ PID=$game.Id; Title=$game.MainWindowTitle; Map=$map; Mode='EchoTraversalMode'; Resolution='1920x1080 windowed'; UsedProjectDefault=$UseProjectDefault.IsPresent; Log=$log } | ConvertTo-Json
        exit 0
    }
}
throw "Mansion startup was not verified. See $log"
