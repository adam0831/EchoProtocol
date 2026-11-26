"""Build a recessed, rebated frame and one pane for the 80 cm opening."""

import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_mansion_gym_weights import block, save


def frame(name, profile, finish, height_add=0):
    """Sweep the section around the opening with mitered corners."""
    points = [
        (depth / 100, -side * half / 100, height * (half + height_add) / 100)
        for depth, half in profile
        for side, height in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    faces = []
    for ring in range(len(profile)):
        next_ring = (ring + 1) % len(profile)
        for side in range(4):
            corner = (side + 1) % 4
            faces.append((4 * ring + side, 4 * ring + corner,
                          4 * next_ring + corner, 4 * next_ring + side))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    edit = bmesh.new()
    edit.from_mesh(mesh)
    assert all(edge.is_manifold for edge in edit.edges), name
    bmesh.ops.recalc_face_normals(edit, faces=list(edit.faces))
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()
    mesh.uv_layers.new(name="Metres")
    mesh.materials.append(bpy.data.materials.get(finish) or bpy.data.materials.new(finish))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    output = Path(args[0])
    assert output.is_dir(), output
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if len(args) == 2 and args[1] == "library":
        frame("Oak jamb casing", [
            (-2.4, 100.0), (-2.2, 100.2), (1.0, 100.2), (1.2, 100.0),
            (1.2, 93.7), (1.0, 93.5), (-2.2, 93.5), (-2.4, 93.7),
        ], "Oak", height_add=15)
        save("SM_Mansion_LibraryWindowTrim")
        return
    frame("Anodized window jamb", [
        (-12.5, 40.45), (-12.2, 40.7), (0.1, 40.7), (0.4, 40.4),
        (0.4, 36.6), (0.1, 36.35), (-4.1, 36.35), (-4.1, 37.0),
        (-9.4, 37.0), (-9.4, 36.35), (-12.2, 36.35), (-12.5, 36.6),
    ], "Frame")
    frame("Glazing gasket", [
        (-8.5, 37.08), (-4.9, 37.08), (-4.9, 36.75), (-5.1, 36.45),
        (-8.3, 36.45), (-8.5, 36.75),
    ], "Gasket")
    block("Glazed pane", (-6.7, 0, 0), (.8, 73.5, 73.5), "Glass", .09)
    save("SM_Mansion_PowderRoomWindow")


if __name__ == "__main__":
    main()
