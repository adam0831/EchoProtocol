import unreal
def start():
    script = unreal.Paths.project_dir() + 'Tools/WalkShopStreetKit.py'
    exec(compile(open(script,encoding='utf-8-sig').read(),script,'exec'),{})
unreal.register_slate_post_tick_callback(lambda dt: None)
start()
