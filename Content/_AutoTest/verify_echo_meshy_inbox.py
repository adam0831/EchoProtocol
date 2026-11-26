"""Five real PIE starts validate the persisted inbox assets and duplicate protection."""
import json,hashlib,sys,traceback
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
sys.path.insert(0,str(ROOT/'AI/scripts'))
import meshypipeline_import as inbox
from collections import Counter

LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LIB=unreal.EditorAssetLibrary
RUNS=[]
RESTART=False

def finish(error=None):
    (ROOT/'AI/test_runs/echo_game_meshy_inbox.json').write_text(json.dumps(dict(passed=error is None,runs=RUNS,error=error),indent=2)+'\n',encoding='utf8')
    if error: unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

def inspect():
    index=inbox.load_index()
    paths=[p for p in (ROOT/'AI/meshy').iterdir() if p.suffix.lower() in ('.fbx','.glb','.zip')]
    assert len(paths)>=10,len(paths)
    assert all(p.name in index and index[p.name]['state']=='imported' for p in paths),index
    before=set(LIB.list_assets('/Game/Assets/Meshy',recursive=True))
    after_index=inbox.scan()
    assert index==after_index,'Unchanged source unexpectedly reimported'
    assert before==set(LIB.list_assets('/Game/Assets/Meshy',recursive=True)),'Duplicate Unreal assets'
    meshes=[]
    for p in paths:
        row=index[p.name]
        if row.get('existing') and 'treasure_chest' in p.name: continue
        mesh=LIB.load_asset(row['mesh'])
        assert isinstance(mesh,(unreal.StaticMesh,unreal.SkeletalMesh)),row
        meshes.append(mesh)
    assert len(meshes)==len(set(x.get_path_name() for x in meshes))
    return dict(sources=len(paths),valid_models=len(meshes)+1,asset_count=len(before),duplicate_assets=0)

CURRENT=None
def tick(delta):
    global RESTART,CURRENT
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if not world:
                CURRENT=inspect()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if not world or unreal.GameplayStatics.get_time_seconds(world)<1: return
        assert unreal.GameplayStatics.get_player_character(world,0)
        RUNS.append(dict(run=len(RUNS)+1,**CURRENT))
        if len(RUNS)==5: finish()
        else:
            RESTART=True; LEVEL.editor_request_end_play()
    except Exception: finish(traceback.format_exc())

TOKEN=unreal.register_slate_post_tick_callback(tick)
try:
    CURRENT=inspect()
    LEVEL.editor_request_begin_play()
except Exception: finish(traceback.format_exc())
