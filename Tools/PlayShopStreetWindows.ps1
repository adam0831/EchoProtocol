param(
    [string]$Editor = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe'
)

$project = Join-Path (Split-Path -Parent $PSScriptRoot) 'Faultline.uproject'
if (!(Test-Path -LiteralPath $Editor -PathType Leaf)) {
    throw 'Pass the full path to UnrealEditor.exe with -Editor.'
}
$arguments = @(
    ('"{0}"' -f $project),
    '/Game/Maps/L_Xinyi_ShopStreet',
    '-game',
    '-windowed',
    '-ResX=1600',
    '-ResY=900'
)
Start-Process -FilePath $Editor -ArgumentList $arguments
