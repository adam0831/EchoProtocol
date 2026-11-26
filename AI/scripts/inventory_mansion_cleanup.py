"""Record package, actor and runtime dependencies before changing legacy content."""
import json
import re
from collections import Counter
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
CONTENT = ROOT / 'Content'
ACTIVE_MAP = '/Game/Maps/L_EchoProtocol_Operations'
BASE_LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
REGISTRY = unreal.AssetRegistryHelpers.get_asset_registry()
OPTIONS = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=True,
    include_hard_management_references=True,
)


def source_references():
    sources = [ROOT / 'Faultline.uproject']
    sources.extend((ROOT / 'Config').rglob('*.ini'))
    for pattern in ('*.cpp', '*.h', '*.cs', '*.ini'):
        sources.extend((ROOT / 'Source').rglob(pattern))
    references = {}
    for file in sources:
        content = file.read_text(encoding='utf-8-sig', errors='replace')
        for path in set(re.findall(r'/Game/[a-zA-Z0-9_/]+', content)):
            references.setdefault(path.casefold(), set()).add(file.relative_to(ROOT).as_posix())
    return references


def asset_disposition(path, asset_type):
    key = path.casefold()
    if key.startswith('/game/_autotest/'):
        return 'KEEP', 'Automated test support must survive through Final QA.'
    if asset_type == 'World':
        return 'REMOVE', 'Retired map. Operations remains the Windows fallback until a playable mansion exists.' if path == ACTIVE_MAP else 'Retired facility, street, or template map.'
    if re.search(r'(^|/)(m_surface_master|m_pp_bodycam|bp_echofacilitycharacter|bp_echofacilitygamemode)(_|$)', key):
        return 'KEEP', 'Reusable parent material, bodycam, player, or game mode.'
    if key.startswith('/game/_todelete/'):
        return 'REMOVE', 'Previously quarantined content. Recheck references and validate before deletion.'
    if key.startswith(('/game/__externalactors__/', '/game/__externalobjects__/')):
        return 'REMOVE', 'Owned by a retired level. Handle with the owning World Partition level.'
    if key.startswith(('/game/blockout/', '/game/levelprototyping/', '/game/echoprotocol/architecture/')):
        return 'REMOVE', 'Legacy blockout, authored facility geometry or facility-specific material.'
    if key.startswith(('/game/assets/polyhaven/', '/game/assets/ambientcg/', '/game/assets/citysample/',
                       '/game/assets/megascans/', '/game/assets/sketchfab/', '/game/environment/polyhaven/')):
        if any(value in key for value in ('stadium', 'asphalt', 'flood_lights', 'chainlink', 'electrical', 'industrial',
                                         'garage', 'generator', 'rough_concrete', 'roof', 'fence', 'airduct')):
            return 'KEEP', 'Provider stock with a potential service, garage, plant or grounds role. Native-size and style fit remains required.'
        if any(value in key for value in ('vintage', 'antique', 'street_lamp_01', 'street_lamp_02', 'rustic', 'gallinera')):
            return 'REMOVE', 'Provider model identified as incompatible with the contemporary mansion style.'
        return 'KEEP', 'Available provider stock for mansion materials, furnishings or grounds. Individual fit remains required.'
    if key.startswith(('/game/firstperson/', '/game/input/', '/game/characters/', '/game/weapons/', '/game/variant_shooter/')):
        return 'KEEP', 'Shared player, input, animation, equipment or gameplay support. Approved-source audit is required before reuse.'
    if key.startswith(('/game/assets/buildings/', '/game/assets/props/', '/game/assets/surfaces/', '/game/environment/')):
        if re.search(r'(^|[/_])(bo|blockout|xinyi|echo_?facility|weatheringtest|test|prototype|grid)([/_]|$)', key):
            return 'REMOVE', 'Named legacy scene, fixture test or blockout asset.'
        return 'KEEP', 'Shared imported stock or material. Verify provenance and mansion fit before reuse.'
    return 'KEEP', 'Shared editor, game configuration or support asset; retained pending owner review.'


def owning_world(path, world_names):
    for prefix in ('/Game/__ExternalActors__/', '/Game/__ExternalObjects__/'):
        if path.startswith(prefix):
            return next((world for world in world_names if path.startswith(prefix + world.removeprefix('/Game/') + '/')), '')
    return ''


def inventory_level(path, is_partitioned):
    if not BASE_LEVELS.load_level(path):
        raise RuntimeError(f'Could not load {path}')
    world = EDITOR.get_editor_world()
    if world.get_name() != path.rsplit('/', 1)[-1]:
        raise RuntimeError(f'Unexpected current world {world.get_name()} while opening {path}')
    result = {}
    if is_partitioned:
        for descriptor in unreal.WorldPartitionBlueprintLibrary.get_actor_descs() or ():
            native_class = descriptor.get_editor_property('native_class')
            actor_path = str(descriptor.get_editor_property('actor_path'))
            result[actor_path] = dict(
                label=str(descriptor.get_editor_property('label')),
                actor_class=native_class.get_name() if native_class else 'Unknown',
                actor_path=actor_path,
                stored_in=str(descriptor.get_editor_property('actor_package')),
            )
    for actor in SCENE.get_all_level_actors():
        actor_path = actor.get_path_name()
        result.setdefault(actor_path, dict(label=actor.get_actor_label(), actor_class=actor.get_class().get_name(),
                                           actor_path=actor_path, stored_in=path))
    for entry in result.values():
        if entry['actor_class'] in ('PlayerStart', 'NavMeshBoundsVolume') and path == ACTIVE_MAP:
            entry.update(action='KEEP', reason='Test and startup reference while Operations provides the Windows fallback.')
        else:
            entry.update(action='REMOVE', reason='Placed actor belongs to a retired map. Reusable asset and class decisions are listed separately.')
    actors = sorted(result.values(), key=lambda entry: (entry['label'], entry['actor_path']))
    unreal.log(f'[MansionInventory] {path}: {len(actors)} actors, partitioned={is_partitioned}')
    return dict(path=path, world_partition=is_partitioned, actors=actors)


def write_report(asset_rows, level_rows):
    def cell(value):
        return str(value).replace('|', '\\|').replace('\n', ' ')
    counts = Counter(asset['action'] for asset in asset_rows)
    lines = [
        '# Mansion Phase 1 cleanup inventory', '',
        f"Inspected {len(asset_rows)} packages and {sum(len(level['actors']) for level in level_rows)} placed or partitioned actors across {len(level_rows)} maps.",
        f"The package decisions list {counts['KEEP']} KEEP and {counts['REMOVE']} REMOVE. A REMOVE decision is a candidate. Registry or runtime use must be resolved before quarantine.",
        '', '[Machine-readable inventory](mansion_cleanup_inventory.json) · [Verification backup](mansion_phase1_backup.json)',
        '', '## Unreal packages', '',
        '| Decision | Package | Reason | References and staging status |', '| --- | --- | --- | --- |',
    ]
    for asset in asset_rows:
        blockers = ', '.join(asset['runtime_refs'] + asset['package_refs'])
        status = asset['staging']
        lines.append(f"| {asset['action']} | `{asset['path']}` | {cell(asset['reason'])} | {cell(status)}{cell(' · '+blockers) if blockers else ''} |")
    for level in level_rows:
        lines.extend(['', f"## {level['path']}", '',
                      '| Decision | Actor | Class | Reason |', '| --- | --- | --- | --- |'])
        for actor in level['actors']:
            lines.append(f"| {actor['action']} | {cell(actor['label'])} · `{actor['actor_path']}` | {actor['actor_class']} | {actor['reason']} |")
    (AI / 'cleanup_log.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (AI / 'mansion_cleanup_inventory.json').write_text(
        json.dumps(dict(assets=asset_rows, levels=level_rows), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def run():
    assert (AI / 'mansion_phase1_backup.json').is_file()
    REGISTRY.wait_for_completion()
    asset_types = {str(asset.package_name): str(asset.asset_class_path.asset_name)
                   for asset in REGISTRY.get_assets_by_path('/Game', recursive=True)}
    files = sorted({f'/Game/{file.relative_to(CONTENT).with_suffix("").as_posix()}'
                    for extension in ('*.uasset', '*.umap') for file in CONTENT.rglob(extension)})
    file_paths = {path.casefold(): path for path in files}
    world_names = sorted(f'/Game/{file.relative_to(CONTENT).with_suffix("").as_posix()}' for file in CONTENT.rglob('*.umap'))
    owners = {path: owning_world(path, world_names) for path in files}
    partition_levels = {owner for owner in owners.values() if owner}
    cache = source_references()
    asset_rows = []
    for path in files:
        kind = 'World' if path in world_names else asset_types.get(path, 'External package' if owners[path] else 'Unregistered')
        action, reason = asset_disposition(path, kind)
        package_refs = []
        runtime_refs = []
        staging = 'Retain'
        if action == 'REMOVE':
            package_refs = sorted(set(str(ref) for ref in REGISTRY.get_referencers(path, OPTIONS) or [] if str(ref).casefold() != path.casefold()))
            runtime_refs = sorted(cache.get(path.casefold(), []))
            if path.casefold().endswith('_builddata'):
                base = file_paths.get(path.removesuffix('_BuiltData').casefold())
                if base and base not in package_refs:
                    package_refs.append(base)
            if owners[path] or path in partition_levels:
                staging = 'Hold as World Partition set'
            elif path == ACTIVE_MAP or package_refs or runtime_refs:
                staging = 'Hold for live references'
            elif kind == 'Unregistered':
                staging = 'Hold until package is recognized'
            elif path.startswith('/Game/_ToDelete/'):
                staging = 'Already quarantined, pending verification'
            else:
                staging = 'Eligible for independent quarantine'
        asset_rows.append(dict(path=path, asset_type=kind, action=action, reason=reason, owner=owners[path],
                               package_refs=package_refs, runtime_refs=runtime_refs, staging=staging))
    level_rows = [inventory_level(path, path in partition_levels) for path in world_names]
    write_report(asset_rows, level_rows)
    unreal.log(f'[MansionInventory] Wrote {len(asset_rows)} packages and {len(level_rows)} maps')


try:
    run()
finally:
    unreal.SystemLibrary.quit_editor()
