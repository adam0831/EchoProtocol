"""Write and update the player-facing checklist. The build log holds technical details."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path
from time import sleep


ROOT = Path('D:/Projects/Faultline')
AI = ROOT / 'AI'
TARGET = AI / 'CHECKLIST.md'
STATUS_FILE = AI / 'scripts/mansion_checklist_state.json'
QUEUE_FILE = AI / 'scripts/mansion_checklist_queue.json'
RULE = re.compile(r'^- \[([ x>!~])\] (.+?) <!-- step:([a-z0-9_-]+) -->$')
CHECK_COUNT = re.compile(r' \([0-5] of 5 checks passed\.\)$')
PARTS = ('Map','Game','Defense missions','Final checks')


def layout():
    body = []

    def section(name, part=False):
        body.extend(['', ('## ' if part else '### ') + name, ''])

    def step(key, label, state=' ', note=''):
        if note:
            label += ' ' + note
        body.append(f'- [{state}] {label} <!-- step:{key} -->')

    section('Map',True)
    section('Start the new home')
    step('keep_copy','Save a spare copy of the game.','x','Done: both old maps have safe copies.')
    step('old_list','List what can go from the old maps.','x','Done: every old level and item was listed.')
    step('old_bits','Clear out the unused old pieces.','x','Done: 88 pieces removed and five checks passed.')
    step('bare_land','Start a brand-new map.','x','Done: the new map passed five checks.')
    step('rock_bank','Put down the rock bank.','x','Done: the player stood on it five times.')
    step('bank_plants','Plant the rock bank.','x','Done: two trees and four shrubs passed five checks.')
    step('bank_models','Check the new land uses approved models.','x','Done: all seven models passed five checks.')
    step('start_spot','Put the player start on the new land.','x','Done: the player appeared in the right spot five times.')
    step('walk_start','Walk on the new land.','x','Done: five walks passed.')
    step('crouch_start','Crouch on the new land.','x','Done: five crouch checks passed.')
    step('jump_start','Jump on the new land.','x','Done: the player jumped 45 cm and landed five times.')
    step('fall_start','Return the player after a fall.','x','Done: the player came back five times.')
    step('default_start','Make the game open on the new estate land.','>')
    step('put_old_away','Move both old office maps into safe storage.')
    step('delete_old','Remove both old office maps from the project.')
    step('bank_view','Compare the rock bank with the real photos.')
    step('publish_start','Open the new land for a play test.')

    section('Draw the rooms')
    for key,name,note in (
        ('plan_rules','Save the game design','the original design is saved'),
        ('plan_study','Study five real homes','five real homes were checked'),
        ('plan_b','Draw the basement','the basement plan passed five checks'),
        ('plan_g','Draw the ground floor','the ground floor plan passed five checks'),
        ('plan_f','Draw the upstairs rooms','the upstairs plan passed five checks'),
        ('plan_r','Draw the roof','the roof plan passed five checks'),
        ('plan_yard','Draw the grounds','the grounds plan passed five checks'),
        ('plan_hooks','Mark the places that matter in a mission','the entry, goal and escape spots are on the plan'),
        ('plan_quiet','Measure the quiet route on paper','the route is 48.2 m and still needs an in-game timer'),
    ):
        step(key,name+'.','x','Done: '+note+'.')

    section('Find building pieces')
    step('wall_set','Find walls with real depth.','!','Stuck: the installed wall pieces have no depth.')
    step('floor_set','Find solid floor pieces.','!','Stuck: the game has no approved pieces that fit the house.')
    step('door_set','Find house doors that fit their frames.','!','Stuck: the doors in the house plan still need models.')
    step('stair_set','Find stairs tall enough for the house.','!','Stuck: the matching stairs need a download and a size check.')
    for key,label in (
        ('look_windows','Find framed windows for the house.'),
        ('look_roof','Find roof pieces with safe edges.'),
        ('look_drain','Find a pipe big enough for the drainage path.'),
        ('look_lift','Find a lift that fits the lift room.'),
        ('look_wood','Find the wood finish for the bedrooms.'),
        ('look_stone','Find the stone finish for the ground floor.'),
        ('look_tile','Find the tile finish for the bathrooms.'),
        ('look_sky','Find a real sky image for the light.'),
        ('look_credits','List who made the new building pieces.'),
    ):
        step(key,label)

    plan = json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    floor_names = {'B1':'basement','G':'ground floor','F1':'upstairs','R':'roof'}
    words = {
        'SPA':'indoor pool','CIN':'cinema','WC_B':'staff bathroom','SEC':'security room',
        'PLANT':'basement machine room','SVC':'back stairs','LIFT':'lift room',
        'FOY':'front hall','SCULL':'staff kitchen','WC_G':'small guest bathroom',
        'LIB':'library','SAFE_HALL':'hall outside the safe room','PANIC':'safe room',
        'D_BATH':'bedroom D bathroom','A_BATH':'bedroom A bathroom',
        'B_BATH':'bedroom B bathroom','C_BATH':'bedroom C bathroom',
        'R_WALK':'roof path','PLANT_R':'roof machine room','GRAND':'big stairs',
    }
    for floor,record in plan['rooms'].items():
        section('Build the '+floor_names[floor])
        for room,label,_,_,_,_,zone in record['rooms']:
            key = floor.lower()+'_'+room.lower()
            if room in ('VOID','LIGHT'):
                step(key+'_edge','Make the edge safe around the '+('open space above the hall' if room=='VOID' else 'open space that lets light into the basement')+'.')
                continue
            readable = words.get(room,label.lower().replace(' / ',' and ').replace('wellness','pool').replace('vestibule','hall'))
            if room in ('SVC','LIFT'):
                readable += ' on the '+floor_names[floor]
            step(key+'_study',f'Find five real photos of a space like the {readable}.')
            if zone == 'outside':
                step(key+'_pave',f'Put down the ground surface on the {readable}.')
                step(key+'_edge',f'Put a safe edge around the {readable}.')
                step(key+'_walk',f'Walk across the {readable}.')
                continue
            step(key+'_floor',f'Put down the floor in the {readable}.')
            for wall in ('north','east','south','west'):
                step(key+'_'+wall,f'Fit the {wall} wall of the {readable}.')
            step(key+'_ceiling',f'Put up the ceiling in the {readable}.')
            step(key+'_edgefloor',f'Check the floor edges in the {readable} for holes.')
            step(key+'_edgewalls',f'Check the wall corners in the {readable} for holes.')
            step(key+'_edgetop',f'Check the ceiling edges in the {readable} for holes.')
            step(key+'_door',f'Fit the doorway for the {readable}.')
            step(key+'_walk',f'Walk into the {readable}.')
        for i,(room,side,_,_,_) in enumerate(record['windows'],1):
            key = floor.lower()+'_window_'+str(i)
            label = next(row[1] for row in record['rooms'] if row[0]==room).lower().replace(' / ',' and ')
            edge = {'N':'north','E':'east','S':'south','W':'west'}[side]
            step(key,f'Fit {label} window {i} on the {edge} side.')

    section('Make the ways up and down')
    for key,label in (
        ('grand_steps','Join the steps on the big stairs.'),
        ('grand_top','Join the big stairs to the upstairs floor.'),
        ('grand_rail','Put a handrail along the big stairs.'),
        ('grand_walk','Walk up the big stairs without getting stuck.'),
        ('grand_down','Walk down the big stairs without getting stuck.'),
        ('svc_bottom','Join the back stairs to the basement floor.'),
        ('svc_ground','Join the back stairs to the ground floor.'),
        ('svc_upper','Join the back stairs to the upstairs floor.'),
        ('svc_roof','Join the back stairs to the roof.'),
        ('svc_rail','Put a handrail along the back stairs.'),
        ('svc_walk','Walk up the back stairs.'),
        ('svc_down','Walk down the back stairs.'),
        ('lift_ladder','Put a climbable ladder inside the lift space.'),
        ('lift_bottom','Make the player step off the lift ladder at the bottom.'),
        ('lift_top','Make the player step off the lift ladder at the top.'),
        ('lift_drop','Make the player let go when they jump from the lift ladder.'),
        ('outside_steps','Put the garden stairs by the terrace.'),
        ('outside_rail','Put a handrail along the garden stairs.'),
        ('outside_walk','Walk down the garden stairs.'),
    ):
        step(key,label)

    section('Finish and furnish each room')
    for floor,record in plan['rooms'].items():
        for room,label,_,_,_,_,zone in record['rooms']:
            if zone in ('outside','core'):
                continue
            key = floor.lower()+'_'+room.lower()
            readable = words.get(room,label.lower().replace(' / ',' and ').replace('wellness','pool'))
            for suffix,what in (('finishfloor','Finish the floor'),('finishwall','Finish the walls'),
                                ('finishceiling','Finish the ceiling'),('primarything','Place the main furniture group'),
                                ('smallthings','Place one group of small everyday things'),('light','Place the main lights'),
                                ('lightcheck','Check the light from where the player stands'),
                                ('match','Compare a player view with the real photos')):
                step(key+'_'+suffix,f'{what} in the {readable}.')

    section('Build the grounds')
    for key,place in (
        ('gate','front gate'),('post','guard hut'),('drive','driveway'),('court','front yard'),
        ('park','visitor parking'),('wall','outside wall'),('road','staff road'),
        ('terrace','garden terrace'),('pool','outside pool'),('poolhouse','pool house'),
        ('lawn','north lawn'),('pad','helicopter landing spot'),('ditch','drainage ditch'),
        ('pipe','drainage pipe'),('gardenpath','garden path'),('hills','distant hills'),
        ('nearby','nearby homes'),
    ):
        step('yard_'+key+'_study',f'Find five real photos for the {place}.')
        step('yard_'+key+'_fit',f'Put the {place} in place.')
        step('yard_'+key+'_check',f'Compare the {place} with the real photos.')
    section('Mark the mission places')
    for key,label in (
        ('enter_front','Mark where the squad starts at the front door.'),
        ('enter_service','Mark where the squad starts by the garage.'),
        ('enter_drain','Mark where the squad starts by the drain.'),
        ('enter_roof','Mark where attackers can get onto the roof.'),
        ('enter_balcony','Mark where attackers can reach the balcony.'),
        ('obj_study','Put the mission item in the study safe.'),
        ('obj_server','Put the mission item in the security room.'),
        ('obj_safe','Put the mission item in the safe room.'),
        ('exit_pad','Mark the helicopter landing spot as an escape route.'),
        ('exit_drain','Mark the drain as an escape route.'),
        ('exit_garden','Mark the garden stairs as an escape route.'),
        ('exit_garage','Mark the garage as an escape route.'),
        ('safe_vip','Mark a room where a person can hide.'),
        ('fallback_point','Mark a second place to fall back to.'),
        ('reinforce_spot','Mark a door the team can block.'),
        ('drain_time','Time the quiet run through the drain and back.'),
    ):
        step(key,label)
    for floor,where in floor_names.items():
        step('power_'+floor.lower(),f'Put the power switch on the {where}.')
        step('alarm_'+floor.lower(),f'Put an alarm button on the {where}.')
        step('vent_'+floor.lower(),f'Add one crawl space on the {where}.')
        step('surface_'+floor.lower(),f'Give footsteps the right sound on the {where}.')

    section('Game',True)
    groups = (
      ('g1','How the player moves and shoots',(
        'walk with weight','slow down smoothly','run faster','get tired while running','crouch','lean left',
        'lean right','climb over low cover','see the body camera bend the edges','see the camera move while walking',
        'see the camera adjust to darkness','see a little blur during a fast turn','feel the camera shake under fire',
        'hold a gun with the player’s arms','aim down the sights','feel the gun kick','reload with rounds left',
        'reload an empty gun','look through the magazine window','use the second gun','see a bullet mark',
        'see a bullet pass through a thin wall','choose lighter armor','choose heavier armor','raise the wrist screen',
        'see the next goal on the wrist screen','see teammate health on the wrist screen','get knocked down','die')),
      ('g2','Guards',(
        'see a guard walk a route','see a guard hold a post','get spotted in the open','get heard on a wooden floor',
        'see a guard get curious','see a guard search','see a guard fight','see a guard take cover',
        'see a guard move around the side','see a guard back up','see the guards react when their leader falls',
        'see helmet protection work','see a shield stop shots','see a visor shorten a flash','see a flashed guard fire blindly',
        'see later guards change gear after repeated flash use')),
      ('g3','How the game reacts to the player',(
        'let the game notice fast movement','let the game notice accurate shots','let the game notice loud actions',
        'let the game notice tool use','see the shutters close after a fast run','see guards search during a slow run',
        'see guards get armor after accurate fire','see guards push after missed shots','hear an alarm after noisy play',
        'keep the doors unlocked on a quiet run','see guards counter repeated tools','see the power go out',
        'see a guard climb through a vent','find the goal after it moves','escape the trap room','finish the quick quiet run')),
      ('g4','Teammates',(
        'choose one teammate','choose two teammates','choose three teammates','ask the team to follow',
        'ask one teammate to wait at a door','ask one teammate to watch a hallway','ask the team to clear a room',
        'ask a teammate to place a charge','ask two teammates to cover each other','see an ally pull a hurt teammate to cover',
        'give an order by pointing','say an order out loud','hear a teammate repeat the order','point to give an order when voice fails')),
      ('g5','Survive alone',(
        'see the wrist screen change after the team falls','lose team orders after the team falls',
        'see guards hunt the lone player','cut power in one room','use night vision in the dark',
        'block a door with a wedge','pull an alarm to split the guards','shoot an extinguisher to fill the air',
        'see through white dust with a heat sight','find a backup way out','escape alone through the lift space')),
      ('g6','Before and after a mission',(
        'see the house plan before starting','choose Attack at the start','choose the front entry','choose the service entry',
        'choose the drain entry','pick a main gun','pick a second gun','pick a piece of armor','pick a tool for the squad',
        'pick up the mission item','reach an escape spot','see a mission result')),
      ('g7','Tools',(
        'slide a camera under a door','look through a heat sight','put a wedge under a door',
        'open a door with a charge','throw a flash','throw smoke','switch on night vision','see an enemy trap work')),
      ('g8','Sound',(
        'hear a person behind you','hear a shot in the stairs','hear a shot in a big room','hear ringing after a blast',
        'hear voices echo in an empty space','hear steps on stone','hear steps on carpet','hear steps on gravel',
        'hear wind in the garden','hear the air system indoors')),
      ('g9','Final look and speed',(
        'see light bounce in the front hall','see clean reflections in a window','see smoke drift across a room',
        'see a gun flash light the wall','see small marks on metal','see fine stone detail up close',
        'measure how smoothly the game runs in a full-sized window')),
    )
    for prefix,title,actions in groups:
        section(title)
        for i,action in enumerate(actions,1):
            target=action[0].upper()+action[1:]
            step(f'{prefix}_{i}_look',f'Find five real examples for this action: {action}.')
            step(f'{prefix}_{i}_make',target+'.')
            step(f'{prefix}_{i}_check',f'Compare our game with the examples for this action: {action}.')
        step(prefix+'_full','Run the tests for this whole part five times.')

    section('Defense missions',True)
    section('Get ready and hold the house')
    defense = (
        'choose Defense at the start','choose Protect a Person','choose Protect a Thing','choose Hold and Escape',
        'see where the attack might start','watch the time left to get ready','strengthen a door',
        'strengthen a window','lower a shutter','wedge a door closed','put out a camera','put out a movement alarm',
        'turn off the lights before the attack','tell a teammate where to stand','tell the person to hide',
        'tell the person to move','tell the person to follow','see the person take cover',
        'win by keeping the person alive','lose when the person dies','win by keeping the item safe',
        'lose when the item is taken','lose when the item is broken','hold until the helicopter arrives',
        'bring the person to the helicopter','bring the item to the helicopter','lose when the escape fails',
        'see attackers scout first','see attackers use the front door','see attackers use the garage',
        'see attackers use the drain','see attackers reach the roof','see attackers reach the balcony',
        'see two groups attack at once','see attackers use a charge','see attackers throw a flash',
        'see attackers throw smoke','see attackers cut power','see attackers come in waves',
        'see attackers switch away from a guarded door','see attackers find a weak spot','see attackers flush out a team hiding together',
        'see fewer attackers when the team struggles','see stronger attackers when the team wins easily',
        'tell a teammate to guard a door','tell a teammate to watch a window','tell two teammates to cover the same hall',
        'tell a teammate to guard the person','tell a teammate to move the person','tell a teammate to fall back',
        'tell a teammate to block a door','give a defense order by voice','move the person to a spare safe room',
        'take the item down the backup route','finish the mission after the rest of the team falls',
    )
    for i,action in enumerate(defense,1):
        step(f'def_{i}_look',f'Find five real examples for this action: {action}.')
        step(f'def_{i}_make',action[0].upper()+action[1:]+'.')
        step(f'def_{i}_check',f'Compare our game with the examples for this action: {action}.')
    step('def_all','Run all the defense tests five times.')

    section('Final checks',True)
    section('Play through the finished game')
    for key,label in (
        ('no_holes','Check every floor for holes.'),
        ('no_float','Check that every piece rests where it should.'),
        ('no_wrong','Check that every visible piece comes from an approved source.'),
        ('shots','Save a final picture of each room.'),
        ('attack_front','Finish an Attack mission through the front door.'),
        ('attack_garage','Finish an Attack mission through the garage.'),
        ('attack_drain','Finish an Attack mission through the drain.'),
        ('alone_end','Finish an Attack mission alone.'),
        ('def_person_end','Win and lose Protect a Person.'),
        ('def_thing_end','Win and lose Protect a Thing.'),
        ('def_escape_end','Win and lose Hold and Escape.'),
        ('def_alone_end','Bring the person out after the team falls.'),
        ('all_five','Play the whole game with automatic checks five times.'),
        ('last_speed','Check how smoothly the final game runs.'),
        ('clear_tests','Take out the test tools after the final checks.'),
        ('last_open','Open the finished game at the player start.'),
    ):
        step(key,label)
    return body


def summarize(body, queue):
    progress = {part:Counter() for part in PARTS}
    all_steps = []
    seen = set()
    part = None
    for line in body:
        if line.startswith('## '):
            part = line.removeprefix('## ')
        match = RULE.match(line)
        if match:
            state,label,key = match.groups()
            assert key not in seen, key
            seen.add(key)
            progress[part][state] += 1
            all_steps.append((state,label,key))
    active = [label for state,label,_ in all_steps if state == '>']
    assert len(active) <= 1
    waiting = {key:label for state,label,key in all_steps if state == ' '}
    pending = [waiting[key] for key in (waiting if queue is None else queue) if key in waiting][:3]
    held = [label for state,label,_ in all_steps if state == '!']
    skipped = [label for state,label,_ in all_steps if state == '~']
    total = len(all_steps) - len(skipped)
    done = sum(v['x'] for v in progress.values())
    parts = ' · '.join(
        f'{name}: {row["x"]/max(1, sum(row.values()) - row["~"]):.1%}'
        for name,row in progress.items()
    )
    return ['# Echo Protocol live checklist','',
            f'**Now doing:** {active[0] if active else "No step is running."}',
            f'**Done:** {done} of {total} planned steps ({done/max(1, total):.1%})',
            f'**Progress:** {parts}','',
            '**Stuck on**','',*([f'- {label}' for label in held] or ['None.']), '',
            '**Skipped**','',*([f'- {label}' for label in skipped] or ['None.']), '',
            '**Next three steps**','',*([f'{i}. {label}' for i,label in enumerate(pending,1)] or ['No step is queued.']),'',
            'Each step stays small and is checked off after five good test runs. The game opens when the planned checkpoint is verified. [Build log](build_log.md) · [Longer time estimates](mansion_time_estimates.md)','']


def publish(temporary, target):
    # Windows readers can briefly hold a file open during an atomic replacement.
    for attempt in range(8):
        try:
            temporary.replace(target)
            return
        except PermissionError as error:
            if getattr(error, 'winerror', None) not in (5, 32, 33) or attempt == 7:
                raise
            sleep(.12 * (attempt + 1))


def write(body, clean=False, next_steps=None):
    queue = next_steps
    if queue is None and QUEUE_FILE.is_file():
        queue = json.loads(QUEUE_FILE.read_text(encoding='utf-8'))
    header = summarize(body,queue)
    if next_steps is not None:
        ids = {match[3] for line in body if (match := RULE.match(line))}
        assert len(set(next_steps)) == len(next_steps) and all(key in ids for key in next_steps), next_steps
        temporary = QUEUE_FILE.with_suffix('.tmp')
        temporary.write_text(json.dumps(next_steps,indent=1)+'\n',encoding='utf-8')
        publish(temporary,QUEUE_FILE)
    visible = body
    if clean:
        visible = [re.sub(r' <!-- step:[a-z0-9_-]+ -->$', '', line) for line in body]
        data_file = STATUS_FILE.with_suffix('.tmp')
        data_file.write_text(json.dumps(body,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        publish(data_file,STATUS_FILE)
    preserved_windows_sections = []
    if TARGET.is_file():
        prior = TARGET.read_text(encoding='utf-8')
        start = prior.find('### Windows foyer graphics pass\n')
        end = prior.find('\n## Map\n')
        if 0 <= start < end:
            preserved_windows_sections = prior[start:end].rstrip().splitlines() + ['']
    content = '\n'.join(header + preserved_windows_sections + visible).rstrip() + '\n'
    temporary = TARGET.with_suffix('.tmp')
    temporary.write_text(content,encoding='utf-8')
    publish(temporary,TARGET)
    print('\n'.join(header))


argp = argparse.ArgumentParser()
argp.add_argument('--initialize',action='store_true')
argp.add_argument('--finish')
argp.add_argument('--note',default='')
argp.add_argument('--activate')
argp.add_argument('--defer')
argp.add_argument('--hold',action='store_true')
argp.add_argument('--release')
argp.add_argument('--amend-blocker')
argp.add_argument('--skip')
argp.add_argument('--clean-markdown',action='store_true')
argp.add_argument('--checks-passed',type=int,choices=range(6))
argp.add_argument('--next',nargs='*',metavar='STEP')
args = argp.parse_args()
clean = args.clean_markdown or STATUS_FILE.is_file()
if args.initialize:
    write(layout(),clean,args.next)
else:
    if STATUS_FILE.exists():
        sections = json.loads(STATUS_FILE.read_text(encoding='utf-8'))
    else:
        previous = TARGET.read_text(encoding='utf-8')
        sections = ('\n## Map\n'+previous.split('\n## Map\n',1)[1]).splitlines()
    finished = False
    activated = False
    deferred = False
    released = False
    amended = False
    skipped = False
    body = []
    for line in sections:
        row = RULE.match(line)
        if row:
            state,label,key = row.groups()
            if args.checks_passed is not None and state == '>':
                label = CHECK_COUNT.sub('',label) + f' ({args.checks_passed} of 5 checks passed.)'
            if key == args.finish:
                assert state == '>'
                if not args.hold:
                    assert label.endswith(' (5 of 5 checks passed.)'), 'Complete five checks before ticking a step'
                state = '!' if args.hold else 'x'
                label = CHECK_COUNT.sub('',label)
                label += (' Stuck: ' if args.hold else ' Done: ') + args.note
                finished = True
            if key == args.release:
                assert state == '!'
                state = ' '
                label = label.split(' Stuck: ',1)[0]
                released = True
            if key == args.amend_blocker:
                assert state == '!' and args.note
                label = label.split(' Stuck: ',1)[0]+' Stuck: '+args.note
                amended = True
            if key == args.skip:
                assert state in (' ', '>', '!') and args.note.strip()
                state = '~'
                label = CHECK_COUNT.sub('',label).split(' Stuck: ',1)[0]
                label += ' Skipped: ' + args.note
                skipped = True
            if key == args.activate:
                assert state == ' '
                state = '>'
                activated = True
            if key == args.defer:
                assert state == '>'
                state = ' '
                label = CHECK_COUNT.sub('',label)
                deferred = True
            line = f'- [{state}] {label} <!-- step:{key} -->'
        body.append(line)
    assert finished == bool(args.finish) and activated == bool(args.activate)
    assert deferred == bool(args.defer)
    assert released == bool(args.release) and amended == bool(args.amend_blocker)
    assert skipped == bool(args.skip)
    write(body,clean,args.next)
