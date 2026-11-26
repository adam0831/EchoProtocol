"""Read the loaded Unreal level and export a full actor list without editing it."""
from collections import Counter
import csv
import json
from pathlib import Path
import traceback
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

try:
    world=EDITOR.get_editor_world()
    rows=[]
    for actor in ACTORS.get_all_level_actors():
        if not actor: continue
        rows.append(dict(label=actor.get_actor_label(),actor_name=actor.get_name(),actor_class=actor.get_class().get_name(),folder=str(actor.get_folder_path()),tags='; '.join(str(tag) for tag in actor.tags)))
    rows.sort(key=lambda row:(row['folder'].lower(),row['label'].lower(),row['actor_name']))
    out=ROOT/'AI/current_level_actors.csv'
    with out.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=['label','actor_name','actor_class','folder','tags'])
        writer.writeheader(); writer.writerows(rows)
    counts=Counter(r['actor_class'] for r in rows)
    summary=dict(level=world.get_name(),level_path=world.get_path_name(),count=len(rows),class_counts=dict(counts.most_common()),actors=rows)
    (ROOT/'AI/current_level_actors.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    unreal.log('[ActorList] Exported '+str(len(rows))+' actors from '+world.get_name())
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
