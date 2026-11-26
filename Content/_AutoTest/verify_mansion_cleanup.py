"""Verify the preserved Windows runtime before and after quarantine deletion."""
import json
import re
from collections import deque
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
MAP = '/Game/Maps/L_EchoProtocol_Operations'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
REGISTRY = unreal.AssetRegistryHelpers.get_asset_registry()
COMMAND = unreal.SystemLibrary.get_command_line()
PHASE = re.search(r'-MansionCleanupState=(staged|deleted)', COMMAND)[1]
NUMBER = int(re.search(r'-MansionCleanupRun=(\d+)', COMMAND)[1])
OPTIONS = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=True,
    include_hard_management_references=True,
)
OUT = AI / 'test_runs'
OUT.mkdir(exist_ok=True)
RESULT = OUT / f'mansion_cleanup_{PHASE}_{NUMBER:02}.json'


def get_asset_class(package):
    data = REGISTRY.get_asset_by_object_path(f"{package}.{package.rsplit('/', 1)[-1]}")
    return str(data.asset_class_path.asset_name) if data.is_valid() else ''


def audit_packages():
    REGISTRY.wait_for_completion()
    receipt = json.loads((AI / 'mansion_cleanup_stage.json').read_text(encoding='utf-8'))
    candidates = receipt['staged'] + receipt['already_quarantined']
    assert candidates, 'There are no staged packages to verify'
    if PHASE == 'deleted':
        removals = json.loads((AI / 'mansion_cleanup_deleted.json').read_text(encoding='utf-8'))
        assert removals['deleted'], 'There are no deleted packages to verify'
        for record in removals['deleted']:
            for path in (record['old'], record['new']):
                if path:
                    assert not get_asset_class(path), f'Deleted package still registered: {path}'
    else:
        for record in candidates:
            assert get_asset_class(record['new']) == record['asset_type'], f"Quarantine package missing: {record['new']}"
            if record['old']:
                assert get_asset_class(record['old']) in ('', 'ObjectRedirector'), f"Legacy asset remains live: {record['old']}"
            refs = {str(ref) for ref in REGISTRY.get_referencers(record['new'], OPTIONS) or []}
            assert refs <= {record['old'], record['new']}, f"Reference to {record['new']}: {refs}"
    forbidden = {record[key] for record in candidates for key in ('old', 'new') if record[key]}
    pending = deque([MAP])
    active = set()
    while pending:
        path = pending.popleft()
        if path in active or not path.startswith('/Game/'):
            continue
        active.add(path)
        pending.extend(str(ref) for ref in REGISTRY.get_dependencies(path, OPTIONS) or [])
    assert not forbidden & active, f'Playable map still references retired packages: {forbidden & active}'
    assert not any(path.startswith('/Game/_ToDelete/') for path in active)
    return len(candidates), len(active)


def complete(error=None):
    data.update(passed=error is None, failure=error)
    RESULT.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    unreal.log(f'[MansionCleanupSmoke] {"PASS" if error is None else "FAIL"} {PHASE} run {NUMBER}: {data}')
    if 'handle' in globals():
        unreal.unregister_slate_post_tick_callback(handle)
        LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(delta):
    try:
        world = EDITOR.get_game_world()
        if not world:
            return
        elapsed = state['elapsed'] = state['elapsed'] + delta
        if elapsed < 1.0:
            return
        player = unreal.GameplayStatics.get_player_character(world, 0)
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter', 'Unexpected pawn'
        capsule = player.get_component_by_class(unreal.CapsuleComponent)
        movement = player.get_component_by_class(unreal.CharacterMovementComponent)
        position = player.get_actor_location()
        if 'start' not in state:
            assert abs(position.x - 2430) <= 10 and abs(position.y + 565) <= 10, f'Unexpected spawn at {position}'
            assert abs(capsule.get_scaled_capsule_radius() - 42) < .1
            assert abs(capsule.get_scaled_capsule_half_height() - 90) < .1
            assert abs(movement.get_editor_property('gravity_scale') - 1.0) < .01
            assert movement.is_moving_on_ground(), 'Player is not standing after spawn'
            state.update(start=position, walk_end=None, crouched=False, apex=position.z, jump_started=False)
            data.update(player='EchoTraversalCharacter', spawn_cm=[position.x, position.y, position.z], capsule_cm=[42,180])
        if elapsed < 1.65:
            player.add_movement_input(unreal.Vector(0,1,0), .65, True)
            return
        if state['walk_end'] is None:
            displacement = position.y - state['start'].y
            assert displacement >= 100, f'Lobby approach motion was {displacement:.1f} cm'
            state['walk_end'] = position
            data['walking_displacement_cm'] = round(displacement, 1)
            player.set_crouching(True)
        if elapsed < 2.1:
            state['crouched'] |= capsule.get_scaled_capsule_half_height() < 65
            return
        player.set_crouching(False)
        assert state['crouched'], 'Crouch did not shrink the capsule'
        if elapsed < 2.35:
            return
        if not state['jump_started']:
            assert abs(capsule.get_scaled_capsule_half_height() - 90) < .1, 'Standing space did not restore capsule'
            state.update(jump_started=True, ground=position.z, apex=position.z)
            player.try_jump()
        state['apex'] = max(state['apex'], position.z)
        if elapsed < 3.45:
            return
        jump = state['apex'] - state['ground']
        assert 36 <= jump <= 53, f'Jump was {jump:.1f} cm'
        assert movement.is_moving_on_ground(), 'Player did not land'
        data.update(crouched=True, jump_height_cm=round(jump, 1), landed=True)
        complete()
    except Exception as error:
        complete(repr(error))


data = dict(stage=PHASE, run=NUMBER)
state = dict(elapsed=0.0)
try:
    assert EDITOR.get_editor_world().get_name() == MAP.rsplit('/', 1)[-1]
    data['quarantine_candidates'], data['playable_dependencies'] = audit_packages()
    LEVELS.editor_request_begin_play()
    handle = unreal.register_slate_post_tick_callback(tick)
except Exception as error:
    complete(repr(error))
