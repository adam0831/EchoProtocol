# Echo Protocol (Faultline)

Work-in-progress Unreal Engine 5.8 Windows game project. The main map is
`/Game/Maps/L_EchoProtocol_Mansion_Landscape`. The project filename remains
`Faultline.uproject`.

## Restore and run

1. Install Unreal Engine 5.8, Visual Studio 2022 C++ build tools, Git and Git LFS.
2. Run `git lfs install`, clone this private repository, then run `git lfs pull`.
3. Generate the Visual Studio project files from `Faultline.uproject` and build
   `FaultlineEditor` for Win64 Development.
4. Open the project in Unreal Editor and play the mansion map, or run:

```powershell
& 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe' `
  '<clone path>/Faultline.uproject' /Game/Maps/L_EchoProtocol_Mansion_Landscape `
  -game -windowed -ResX=1920 -ResY=1080 -EchoStartAttack -EchoSquad=2
```

The player walks with WASD, runs with Shift, and uses the existing operation
briefing and teammate controls in-game.

## Project records and assets

- `AI/CHECKLIST.md`: live development checklist; incomplete items are intentional.
- `AI/build_log.md` and `AI/test_runs/`: changes and test results.
- `AI/asset_manifest.json`: imported asset metadata.
- `CREDITS.md`: source attribution and license notes. Model-specific Meshy account
  licenses are not yet verified for distribution.
- `AI/meshy/`: user-approved Meshy model inbox. Archives are source material;
  imported game assets live under `Content/Assets/Meshy/`.
- `SourceArt/`: editable source art and preparation scripts.

This is a private development repository, not a public asset redistribution
license. Imported third-party assets retain their own licenses.

Unreal caches, build output, saves, retired assets, local backups, machine-specific
settings, and reference-photo/screenshot images are excluded from Git. The game
assets, source code, configuration, scripts, manifests, notes and test reports are
tracked. All binary game assets and source model files use Git LFS.

## Meshy importer on another computer

The inbox watcher starts only in the interactive Unreal Editor. Set a local
`AI/meshy/settings.json` containing the installed Blender executable path before
preparing a new FBX:

```json
{"blender": "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"}
```

That machine-specific file and the local import receipts are excluded from Git.
