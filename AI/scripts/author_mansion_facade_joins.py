"""Recess only the south-facing slab edges that overlapped the wall face."""

import json
from pathlib import Path
import sys

import bpy


source, output = map(Path, sys.argv[sys.argv.index('--') + 1:])
output.mkdir(parents=True, exist_ok=True)
standard = (
    'GarageCeiling', 'LibraryCeiling', 'StudyCeiling', 'SuiteABathCeiling',
    'SuiteADressingCeiling', 'SuiteBBathCeiling', 'SuiteBBedroomCeiling',
    'SuiteCBathCeiling', 'SuiteCBedroomCeiling', 'SouthRoofEastDeck',
    'SouthRoofWestDeck',
)
surfaces = {stem: 'MansionAnterooms' for stem in standard}
surfaces['UpperCeiling'] = 'MansionUpstairs'
result = {}
for stem, folder in surfaces.items():
    name = f'SM_Mansion_{stem}'
    original = source / folder / f'{name}.fbx'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(original), use_custom_normals=True)
    mesh_objects = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
    obj, = mesh_objects
    inverse = obj.matrix_world.inverted()
    verts = [(vertex, obj.matrix_world @ vertex.co) for vertex in obj.data.vertices]
    front = max(point.y for _, point in verts)
    back = min(point.y for _, point in verts)
    assert front - back > 1, (name, front, back)
    locations = [point for _,point in verts if front - point.y < .004]
    assert len(locations) >= 4, name
    for vertex, point in verts:
        if front - point.y < .004:
            point.y -= .02
            vertex.co = inverse @ point
    obj.data.update()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    target = output / original.name
    bpy.ops.export_scene.fbx(
        filepath=str(target), use_selection=True, axis_forward='-Y', axis_up='Z',
        object_types={'MESH'}, bake_anim=False, mesh_smooth_type='FACE',
    )
    result[name] = {'fbx': str(target), 'source': str(original), 'edge_cm': round(front * 100, 3),
                    'moved_vertices': len(locations), 'recess_cm': 2,
                    'size_cm': [round((max(point[i] for _, point in verts)-min(point[i] for _, point in verts))*100, 3) for i in range(3)]}

(output / 'meshes.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
