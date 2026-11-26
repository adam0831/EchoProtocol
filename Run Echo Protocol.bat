@echo off
setlocal
set "UE=C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%UE%" (
    echo Unreal Engine 5.8 was not found. Check the installation.
    pause
    exit /b 1
)
if not exist "%~dp0Faultline.uproject" (
    echo Faultline.uproject was not found. Put this file in the project directory.
    pause
    exit /b 1
)
start "" "%UE%" "%~dp0Faultline.uproject" /Game/Maps/L_EchoProtocol_Mansion_Landscape -game -windowed -ResX=1920 -ResY=1080 -NoSplash -NoLiveCoding -EchoStartAttack -EchoSquad=2
