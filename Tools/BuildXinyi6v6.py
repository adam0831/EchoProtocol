import unreal

MAP = '/Game/Maps/L_Xinyi_6v6'
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
if assets.does_asset_exist(MAP):
    raise RuntimeError('Map already exists. Preserve hand edits.')
assert levels.new_level(MAP)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cube_path = '/Game/Blockout/SM_LayoutBlock'
cube = assets.load_asset(cube_path) if assets.does_asset_exist(cube_path) else assets.duplicate_asset('/Engine/BasicShapes/Cube', cube_path)
assert cube
materials = {k: assets.load_asset('/Game/Materials/Environment/MI_' + v) for k,v in
             dict(road='Asphalt', wall='Facade', cover='Concrete', mark='Marking', park='Green', metal='Metal').items()}
world.get_world_settings().set_editor_property('default_game_mode',
    unreal.load_class(None, '/Game/Variant_Shooter/Blueprints/BP_ShooterGameMode.BP_ShooterGameMode_C'))

def spawn(cls, name, x, y, z, yaw=0, folder='Layout'):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(x,y,z), unreal.Rotator(yaw=yaw))
    assert a, name
    a.set_actor_label(name)
    a.set_folder_path(folder)
    return a

def block(name,x,y,bottom,w,d,h,material='wall',todo='architecture',yaw=0,folder='Layout'):
    a=spawn(unreal.StaticMeshActor,name,x,y,bottom+h/2,yaw,folder)
    mesh=a.get_component_by_class(unreal.StaticMeshComponent)
    mesh.set_static_mesh(cube)
    mesh.set_collision_profile_name('BlockAll')
    if materials[material]:
        mesh.set_material(0,materials[material])
    a.set_actor_scale3d(unreal.Vector(w/100,d/100,h/100))
    a.set_editor_property('tags',[unreal.Name('TODO:'+todo)])
    return a

def marker(name,x,y,z=140):
    return spawn(unreal.TargetPoint,name,x,y,z,folder='Route Markers')

block('200 m x 200 m | Ground',0,0,-60,20000,20000,60,'road','city_paving')
for x in (-9990,9990):
    block('Playable edge',x,0,0,20,20000,420)
for y in (-9990,9990):
    block('Playable edge',0,y,0,20000,20,420)

# Continuous east-west routes. Four 10 m cuts lead between the plaza and the side lanes.
for y, lane in [(3300,'Shop street'),(-3300,'Residential')]:
    for x,w in [(-5850,3500),(0,6200),(5850,3500)]:
        block(lane+' | street block',x,y,0,w,1800,690)
for x,label in [(-3600,'A'),(3600,'B')]:
    marker(label+' | Shops to plaza',x,3300)
for x,label in [(-3600,'C'),(3600,'D')]:
    marker(label+' | Alleys to plaza',x,-3300)

for x in (-6750,-2250,2250,6750):
    block('Shop frontage',x,7450,0,3650,1800,930)
    block('Residential frontage',x,-7450,0,3650,1800,760)

# Offset partitions create alternating peeks instead of full-length corridors.
for i,x in enumerate((-6200,-3000,0,3000,6200)):
    y=5700 if i%2==0 else 4825
    block('North | Arcade kiosk',x,y,0,470,850,245,'cover','arcade_kiosk')
for i,x in enumerate((-6500,-4600,-2700,-800,800,2700,4600,6500)):
    y=-5200 if i%2==0 else -5980
    block('South | Alley corner',x,y,0,420,2300,360,'wall','residential_corner')

for x in (-5800,-2850,0,2850,5800):
    for y in (-1350,1350):
        y += (450 if x < 0 else -450)
        block('Plaza | Solid cover',x,y,0,430,175,108,'cover','solid_planter',yaw=20 if y>0 else -20)
for x,y in [(-4200,250),(4200,-250),(-1400,-200),(1400,200)]:
    block('Plaza | Sight break',x,y,0,240,680,235,'cover','street_kiosk')

# Separate three exits, with staggered screen walls in front of each spawn cluster.
for side, team, yaw in [(-1,'BLUE',0),(1,'RED',180)]:
    for idx,y in enumerate((-5200,5200)):
        for slot in range(3):
            a=spawn(unreal.PlayerStart,f'{team} | Group {idx+1} | {slot+1}',
                side*9275,y+(slot-1)*160,112,yaw,'Spawns/'+team)
            a.set_editor_property('tags',[unreal.Name(team)])
            a.set_editor_property('player_start_tag',unreal.Name(team))
        block(team+' | Spawn privacy wall',side*8650,y,0,35,1850,310,'wall','spawn_screen')
        block(team+' | Spawn second screen',side*8060,y+(650 if y>0 else -650),0,35,1000,310,'wall','spawn_screen')
    block(team+' | Middle dogleg',side*8150,250,0,35,1700,310,'wall','spawn_screen')

# Balcony occupies a gap in the north separator, with independently accessible stairs.
block('01 | Mall balcony deck',-4950,2100,285,1550,620,15,'metal','balcony_deck')
block('01 | Balcony rail',-4950,1800,300,1550,24,85,'cover','balcony_rail')
for side in (-1,1):
    # Rise 15 cm per tread. West access starts in the plaza; east access starts at connector A.
    for i in range(20):
        block('Balcony stair tread',-4950+side*(775+(19-i)*36),2100,0,36,220,(i+1)*15,
            'cover','balcony_stair',folder='Landmarks/Stairs')
marker('01 | Mall balcony',-4950,2080,455)
block('02 | Clock tower base',2250,-2000,0,600,500,210,'cover','clock_tower')
block('02 | Clock tower shaft',2250,-2000,210,285,285,710,'wall','clock_tower')
block('02 | Clock tower crown',2250,-2000,920,360,360,120,'metal','clock_tower')
marker('02 | Clock tower',2250,-2000,1080)

for name,y in [('North | Shop street',5300),('Mid | Civic plaza',0),('South | Residential alleys',-5300)]:
    marker(name,0,y)

# Template weapons are intentionally not added; this pass defines the map and spawn layout.
sun=spawn(unreal.DirectionalLight,'Sun',0,0,6000,folder='Lighting')
sun.set_actor_rotation(unreal.Rotator(pitch=-48,yaw=-38),False)
light=sun.get_component_by_class(unreal.DirectionalLightComponent)
light.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
light.set_editor_property('intensity',55000.)
light.set_editor_property('atmosphere_sun_light',True)
spawn(unreal.SkyAtmosphere,'Sky atmosphere',0,0,0,folder='Lighting')
sky=spawn(unreal.SkyLight,'Sky fill',0,0,500,folder='Lighting')
sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
pp=spawn(unreal.PostProcessVolume,'Daylight exposure',0,0,0,folder='Lighting')
pp.set_editor_property('unbound',True)
s=pp.get_editor_property('settings')
for key,value in [('override_auto_exposure_min_brightness',True),('auto_exposure_min_brightness',12.0),
                  ('override_auto_exposure_max_brightness',True),('auto_exposure_max_brightness',12.0)]:
    s.set_editor_property(key,value)
pp.set_editor_property('settings',s)
assert levels.save_current_level()
assets.save_loaded_asset(cube)
unreal.log('[Xinyi6v6] Saved 200 m x 200 m layout, 12 starts, four crosslinks and two landmarks')

