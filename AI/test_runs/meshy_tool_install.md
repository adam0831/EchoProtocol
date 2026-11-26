# Meshy CLI installation — 2026-11-26

- Installed per-user Meshy CLI 0.8.5 and Node.js 24.22.3 from the official npm registry and Node.js distribution. Node archive SHA-256 matched the official manifest.
- Local paths: `C:/Users/adam/AppData/Local/Programs/MeshyTools/cli/` and `runtime/node-v24.22.3-win-x64/`.
- Official device authorization completed; a subsequent `auth status` reported authenticated=true and verified=true. Credentials are stored by the CLI outside the game project and are not in Git.
- CLI `doctor`: local_ready=true. Version, Node, API URL configuration, stored credential presence, and working directory checks passed.
- All five original squad models successfully rigged at Meshy, each at 1.8 m; consumed_credits=5 for each, total 25. Task IDs are in `AI/meshy/ArmedSquad/rig_tasks.json`.
- API connectivity subsequently failed with ETIMEDOUT for both balance and rig reads. Safe downloads were retried using the same rig IDs. No rig was generated a second time. No rigged model or walking clip has downloaded yet.
- Unreal integration of those five rigs, held weapons, and gameplay verification remain unfinished. No five-person gameplay claim is made.
