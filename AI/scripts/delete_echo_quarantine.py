"""Delete only verified unused quarantined packages and their unreferenced redirectors."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
lib=unreal.EditorAssetLibrary
registry=unreal.AssetRegistryHelpers.get_asset_registry()
registry.wait_for_completion()
inventory=root/"AI/echo_cleanup_inventory.json"
data=json.loads(inventory.read_text(encoding="utf-8"))
results=[]
for row in data["quarantined"]:
    old,new=row["old"],row["new"]
    if not new.startswith("/Game/_ToDelete/"):
        raise RuntimeError(new)
    if not lib.does_asset_exist(new):
        continue
    refs=lib.find_package_referencers_for_asset(new,load_assets_to_confirm=False)
    # The old redirector is expected. Check its own referencers before removing it.
    old_refs=lib.find_package_referencers_for_asset(old,load_assets_to_confirm=False) if lib.does_asset_exist(old) else []
    unexpected=[str(p) for p in refs if str(p) not in (old,new)]
    old_external=[str(p) for p in old_refs if str(p) not in (old,new)]
    if unexpected or old_external:
        results.append(dict(path=new,action="KEEP",referencers=unexpected+old_external))
        continue
    # Delete through the editor. The registered reference reports and PIE validation precede this step.
    if lib.does_asset_exist(old):
        record=registry.get_asset_by_object_path(old+"."+old.rsplit("/",1)[-1])
        if str(record.asset_class_path.asset_name)!="ObjectRedirector":
            results.append(dict(path=old,action="KEEP",reason="Old path is not a redirector"))
            continue
        if not lib.delete_asset(old):
            results.append(dict(path=old,action="KEEP",reason="Could not remove redirector"))
            continue
    action="REMOVE" if lib.delete_asset(new) else "KEEP"
    results.append(dict(path=new,action=action))
(root/"AI/echo_cleanup_deleted.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
unreal.log(f"[EchoCleanupDelete] Removed {sum(r['action']=='REMOVE' for r in results)} packages")
unreal.SystemLibrary.quit_editor()
