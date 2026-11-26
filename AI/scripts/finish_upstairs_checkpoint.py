"""Reconcile only steps supported by the five recorded upstairs runs."""
import json,re,runpy,sys
from pathlib import Path
from collections import Counter
ROOT=Path('D:/Projects/Faultline');AI=ROOT/'AI'
for stage in ('sprint','access','rooms','furnish','review'):
 r=json.loads((AI/f'test_runs/upper_{stage}.json').read_text(encoding='utf-8'))
 assert r['passed'] and len(r['runs'])==5,stage
statefile=AI/'scripts/mansion_checklist_state.json';body=json.loads(statefile.read_text(encoding='utf-8'))
proof={}
for key in ('grand_steps','grand_top','grand_rail','grand_walk','grand_down'):
 proof[key]='The fitted stairs and landing passed all five walks up and down.'
for room in ('f1_gallery','f1_fam'):
 for suffix in ('floor','north','east','south','west','ceiling','edgefloor','edgewalls','edgetop','walk'):
  proof[room+'_'+suffix]='This part of the upstairs room passed the five room and final route checks.'
 for suffix in ('finishfloor','finishwall','finishceiling','primarything','light','match'):
  proof[room+'_'+suffix]='The upstairs finish and fitted pieces passed five checks. The real-photo comparison is saved.'
proof['g1_3_make']='Hold Shift to run faster; release returns to walking. Five movement trials and five final key-input routes passed.'
proof['f1_fam_smallthings']='The complete plant sits on the floor and passed five support checks.'
coverage=[]
for i,line in enumerate(body):
 m=re.match(r'^- \[([ x>!~])\] (.+?) <!-- step:([a-z0-9_-]+) -->$',line)
 if not m:continue
 status,label,key=m.groups()
 if key in proof and status in (' ','x'):
  coverage.append(key)
 if key in proof and status==' ':
  body[i]=f'- [x] {label} Done: {proof[key]} <!-- step:{key} -->'
statefile.write_text(json.dumps(body,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
(AI/'test_runs/upstairs_shared_coverage.md').write_text('# Shared upstairs test coverage\n\nEach item below was checked in all five relevant whole-area trials. These are shared receipts, not extra invented test sessions. Structure uses upper_rooms.json and upper_review.json; source furniture/contact/light checks use upper_furnish.json and upper_review.json; stairs use upper_access.json plus every subsequent route. Unbuilt bedroom/service/terrace door connections and dedicated light-view checks remain unticked.\n\n'+'\n'.join('- '+k for k in coverage)+'\n',encoding='utf-8')
before=sys.argv[:]
sys.argv=['checklist','--next','g_public_smallthings','g_public_match','g_study_study','g_study_floor']
runpy.run_path(str(AI/'scripts/mansion_live_checklist.py'),run_name='__main__');sys.argv=before
parts={};groups={};part=group=None;pending=[]
for line in body:
 if line.startswith('## '):part=line[3:];parts.setdefault(part,Counter())
 elif line.startswith('### '):group=line[4:];groups.setdefault((part,group),[])
 m=re.match(r'^- \[([ x>!~])\] (.+?) <!-- step:([a-z0-9_-]+) -->$',line)
 if m:
  status,label,key=m.groups();parts[part][status]+=1
  if status in (' ','!','>'):groups[(part,group)].append((status,label));pending.append(key)
rows=['# 還沒完成的工作 — 本次二樓檢查點','','以下逐項來自目前的即時清單。未完成不等於被卡住；沒有素材或帳號阻擋的工作仍保留待做。這是工作步驟的數量，不是遊戲完成品質或工時百分比。','','| 部分 | 已完成 | 尚未完成 | 卡住 |','|---|---:|---:|---:|']
for name,c in parts.items():rows.append(f"| {name} | {c['x']} | {c[' ']+c['>']} | {c['!']} |")
rows+=['','本次已加入：Shift 快跑、3.8 m 折返樓梯、二樓家庭走廊與家庭休息室。其他臥室、浴室、服務區、露台，以及整個遊戲的戰鬥、隊友、任務與防守系統，尚未在這張新豪宅地圖完成驗證。','', '下一個小檢查點：一樓盆栽／收件盤的自動檢查、客人走廊照片比對、書房參考研究。專門的二樓光線檢查、其他房間與露台門也仍在下表。']
for (part,group),items in groups.items():
 if not items:continue
 rows+=['','## '+part+' — '+group,'']
 rows += [f'- [{status}] {label}' for status,label in items]
(AI/'remaining_work.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
print(json.dumps(dict(parts={k:dict(v) for k,v in parts.items()},remaining=len(pending),shared_coverage=len(coverage)),ensure_ascii=False,indent=2))
