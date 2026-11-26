"""Inventory project packages and map actors, and quarantine legacy levels and unreferenced assets."""
import json
from collections import deque
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir())
lib=unreal.EditorAssetLibrary
registry=unreal.AssetRegistryHelpers.get_asset_registry()
registry.wait_for_completion()
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
echo="/Game/Maps/L_EchoProtocol_Facility"
quarantine="/Game/_ToDelete"
options=unreal.AssetRegistryDependencyOptions(include_soft_package_references=True,
    include_hard_package_references=True,include_searchable_names=False,
    include_soft_management_references=True,include_hard_management_references=True)
entries=list(registry.get_assets_by_path("/Game",recursive=True))
by_path={str(row.package_name):row for row in entries}
worlds=sorted(path for path,row in by_path.items() if str(row.asset_class_path.asset_name)=="World")
deps=set()
pending=deque([echo,"/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode"])
while pending:
    name=pending.popleft()
    if name in deps or not name.startswith("/Game/"): continue
    deps.add(name)
    pending.extend(str(p) for p in registry.get_dependencies(name,options) or [])

asset_rows=[]
move={}
for path,row in sorted(by_path.items()):
    cls=str(row.asset_class_path.asset_name)
    if path in deps or path.startswith(("/Game/EchoProtocol/","/Game/Assets/PolyHaven/",
                                        "/Game/Assets/AmbientCG/","/Game/Assets/CitySample/","/Game/Assets/Megascans/","/Game/Assets/Sketchfab/")):
        disposition,why="KEEP","Echo dependency or approved asset library"
    elif path.startswith(("/Game/__ExternalActors__/","/Game/__ExternalObjects__/")):
        disposition,why="KEEP","World Partition package; managed with its owning map"
    elif cls=="World":
        disposition,why="REMOVE","Legacy or template level outside Echo runtime"
        move[path]=True
    elif path.startswith(("/Game/Blockout/","/Game/Assets/","/Game/LevelPrototyping/","/Game/Environment/")):
        refs=[str(r) for r in registry.get_referencers(path,options) or []]
        if not refs:
            disposition,why="REMOVE","Legacy library asset with no registry referencers"
            move[path]=False
        else:
            disposition,why="KEEP","Referenced asset; replace live uses before quarantine"
    else:
        disposition,why="KEEP","Shared gameplay, input, developer or engine integration asset"
    asset_rows.append(dict(path=path,asset_class=cls,action=disposition,reason=why))

# Load each map through the editor so the report covers its loaded actor population.
level_rows=[]
for level in worlds:
    if level.startswith(quarantine): continue
    loaded=levels.load_level(level)
    if not loaded:
        level_rows.append(dict(path=level,loaded=False,actors=[]))
        continue
    rows=[]
    for actor in actors.get_all_level_actors():
        label=actor.get_actor_label()
        action="KEEP" if level==echo else "REMOVE"
        reason="Facility geometry, lighting, camera, gameplay hook or editor service" if action=="KEEP" else "Retired with its legacy level"
        if level==echo and label.startswith("AI_Shots"):
            reason="Required comparison camera"
        rows.append(dict(name=label,path=actor.get_path_name(),class_name=actor.get_class().get_name(),action=action,reason=reason))
    level_rows.append(dict(path=level,loaded=True,actors=rows))
    unreal.log(f"[EchoCleanup] Inventoried {level}: {len(rows)} actors")

assert levels.load_level(echo)
report=dict(assets=asset_rows,levels=level_rows,quarantined=[],blocked=[])
out=root/"AI/echo_cleanup_inventory.json"
out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
for old,is_world in move.items():
    if is_world and any(p.startswith("/Game/__ExternalActors__"+old[len("/Game"):]+"/") for p in by_path):
        report["blocked"].append(dict(path=old,reason="World Partition level retained as a unit"))
        continue
    refs=[p for p in lib.find_package_referencers_for_asset(old,load_assets_to_confirm=False)
          if p not in (old,) and not p.startswith(quarantine+"/")]
    if refs:
        report["blocked"].append(dict(path=old,reason="Referenced",referencers=refs))
        continue
    new=quarantine+old[len("/Game"):]
    if lib.rename_asset(old,new):
        report["quarantined"].append(dict(old=old,new=new))
    else:
        report["blocked"].append(dict(path=old,reason="Unreal rename failed"))
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
unreal.log(f"[EchoCleanup] {len(worlds)} levels and {len(asset_rows)} assets; quarantined {len(report['quarantined'])}, blocked {len(report['blocked'])}")
unreal.SystemLibrary.quit_editor()
