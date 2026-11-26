import unreal

for path in [
    "/Engine/BasicShapes/BasicShapeMaterial",
    "/Engine/BasicShapes/BasicShapeMaterial_Inst",
    "/Engine/EngineMaterials/DefaultMaterial",
    "/Engine/EngineMaterials/WorldGridMaterial",
]:
    asset = unreal.load_asset(path)
    if asset:
        try:
            vectors = [str(x) for x in unreal.MaterialEditingLibrary.get_vector_parameter_names(asset)]
            scalars = [str(x) for x in unreal.MaterialEditingLibrary.get_scalar_parameter_names(asset)]
            unreal.log("[FaultlineArt] %s vectors=%s scalars=%s" % (path, vectors, scalars))
        except Exception as exc:
            unreal.log_warning("[FaultlineArt] %s inspect failed: %s" % (path, exc))
    else:
        unreal.log_warning("[FaultlineArt] Missing %s" % path)
