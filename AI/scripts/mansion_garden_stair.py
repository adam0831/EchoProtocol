"""Measured dimensions for the garden stairs and their adjoining terrace."""

LEFT, RIGHT = 2190, 2340
TOP_Z, LOW_Z = 380, -8
TOP_JOIN, FIRST_STEP, LAST_STEP, LOW_JOIN = 2835, 2960, 3548, 3690
LOW_JOIN_Z = -12
RISERS = 22
RISE = (TOP_Z - LOW_Z) / RISERS
TREAD = (LAST_STEP - FIRST_STEP) / (RISERS - 1)
TREADS_MESH = 'SM_Mansion_GardenStairSteps'
RAIL_MESH = 'SM_Mansion_GardenStairRailings'
SUPPORT_MESH = 'SM_Mansion_GardenStairSupports'
RAMP_MESH = 'SM_Mansion_GardenStairWalkingSurface'
MESHES = (TREADS_MESH, RAIL_MESH, SUPPORT_MESH, RAMP_MESH)
OPEN_FLAG = 'mansion_garden_stair_open'
ORIGIN = (2200, 2830, 0)


def ramp_height(y):
    if y <= FIRST_STEP:
        return TOP_Z
    if y < LAST_STEP:
        return TOP_Z + (LOW_Z - TOP_Z) * (y-FIRST_STEP) / (LAST_STEP-FIRST_STEP)
    return LOW_Z + (LOW_JOIN_Z-LOW_Z) * (y-LAST_STEP) / (LOW_JOIN-LAST_STEP)


def stringer_top(y):
    return 354 - 387 * max(0, y-FIRST_STEP) / (LAST_STEP-FIRST_STEP)


def open_parapet(part):
    return {**part, 'folder': 'Anterooms', 'origin': (1915, 2300, 380),
            'cuts': [(2187, 2787, 374, 2343, 2813, 486)],
            'flush_joint_planes': ((0,2187), (0,2343))}
