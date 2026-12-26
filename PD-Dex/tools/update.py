"""Builds the P&D Dex web app from the newest PADDashFormation data.  Usage: python3 tools/update.py [--force]
Writes out/ (the website) and state.json (what it was built from). Prints 'unchanged' and stops when there is nothing new."""
import json,os,re,shutil,subprocess as sp,sys,hashlib,datetime,urllib.request
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); T='tools'; W='work'; SRC=os.environ.get('PAD_SOURCE','https://github.com/Mapaler/PADDashFormation.git')
force='--force' in sys.argv; run=lambda *a,**k:sp.run(a,check=True,text=True,capture_output=k.pop('get',False),**k)
def flag(k,v):
    print(k,v)
    if os.environ.get('GITHUB_OUTPUT'): open(os.environ['GITHUB_OUTPUT'],'a').write(f'{k}={v}\n')
# 1. newest data, without the pictures
shutil.rmtree(W,ignore_errors=True); os.makedirs(W+'/site')
run('git','clone','-q','--depth','1','--filter=blob:none','--no-checkout',SRC,W+'/src'); git=lambda *a:run('git','-C',W+'/src',*a,get=True).stdout
tree={l.split('\t')[1]:l.split()[2] for l in git('ls-tree','-r','HEAD','monsters-info','images/cards_ja','script-json_data.js').splitlines()}
need={'monsters-info/mon_ja.json':'ja.json','monsters-info/mon_en.json':'en.json','monsters-info/skill_ja.json':'sja.json','monsters-info/skill_en.json':'sen.json','script-json_data.js':'jd.js'}
miss=[f for f in need if f not in tree]
if miss: sys.exit(f'PADDashFormation no longer has {miss}. The live app stays as it is.')
sheets={os.path.basename(f)[6:9]:(f,h) for f,h in tree.items() if re.search(r'/CARDS_\d{3}\.PNG$',f)}
key=hashlib.sha256(json.dumps([[f,tree[f]] for f in need]+sorted((k,v[1]) for k,v in sheets.items())).encode()).hexdigest()[:16]
old=json.load(open('state.json')) if os.path.exists('state.json') else {}
if old.get('source')==key and not force:
    # a small note now and then keeps GitHub from switching the schedule off after 60 quiet days
    age=(datetime.date.today()-datetime.date.fromisoformat(old['checked'])).days
    if age>=30: old['checked']=str(datetime.date.today()); json.dump(old,open('state.json','w'),indent=1)
    flag('changed','false'); print('unchanged'); sys.exit()
git('sparse-checkout','set','--no-cone',*['/'+f for f in need]); git('checkout','-q','HEAD')
for a,b in need.items(): shutil.copy(f'{W}/src/{a}',f'{W}/{b}')
try:
    q=urllib.request.Request('https://api.github.com/repos/Mapaler/PADDashFormation/commits?path=monsters-info/mon_ja.json&per_page=1',headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN']} if os.environ.get('GITHUB_TOKEN') else {})
    day=json.load(urllib.request.urlopen(q,timeout=20))[0]['commit']['committer']['date'][:10]
except Exception: day=git('log','-1','--format=%cs').strip()
d=datetime.date.fromisoformat(day); date=f'{d.day} {d:%B %Y}'
# 2. English names, skills and lists
for f in('build.py','skill.py','names.py','names2.py','tr.txt'): shutil.copy(f'{T}/{f}',W)
for c in(['names.py'],['names2.py'],['build.py',date]):
    r=sp.run([sys.executable,*c],cwd=W,text=True,capture_output=True,env={**os.environ,'PYTHONHASHSEED':'0','PYTHONUTF8':'1'})
    if r.returncode: sys.exit(f'{c[0]} failed. The live app stays as it is.\n{r.stderr[-3000:]}')
    if c[0]=='build.py': print(r.stdout.split('\n')[0][:600])
mons=json.load(open(W+'/site/monsters.json')); ids=sorted(m[0] for m in mons)
# when each monster first appeared: a list made from the project's history, plus what this app has noticed since
seen=json.load(open(T+'/added_base.json')); new=dict(old.get('added',{})); known=set(json.load(open(T+'/known_base.json')))
for i in ids:
    if i not in known and str(i) not in seen and str(i) not in new: new[str(i)]=day
json.dump({**seen,**new},open(W+'/site/added.json','w'),separators=(',',':'))
# 3. checks: anything odd stops here, and the app that is already online stays
L=lambda f:json.load(open(f'{W}/site/{f}')); S={x[0]:x for x in L('skills.json')}; J={x[0] for x in L('jp.json')}
bad=[]; n=len(mons)
if n<max(14550,old.get('monsters',0)-30): bad.append(f'only {n} monsters')
if ids!=sorted(set(ids)): bad.append('a monster appears twice')
if len(S)<9000 or len(J)<15000: bad.append('skills are missing')
if any(len(m)!=22 or not m[1] or not m[2] for m in mons): bad.append('a monster has no name')
if not any('damage' in l for l in S.get(next((m[15] for m in mons if m[0]==13234),0),[0]*4+[[]])[3] or []) : bad.append('a known skill reads wrongly')
if bad: sys.exit('Stopped, the live app stays as it is: '+'; '.join(bad))
# 4. the website
O='out'; shutil.rmtree(O,ignore_errors=True); shutil.copytree('app',O,ignore=shutil.ignore_patterns('finder.js','match.js'))  # left over from the old photo import
for f in('monsters.json','skills.json','leaders.json','awk_names.json','jp.json','version.json','added.json'): shutil.copy(f'{W}/site/{f}',O)
from webapp import wrap; wrap(O)
top=max(ids)
json.dump(dict(source=key,data=date,monsters=n,newest=top,checked=str(datetime.date.today()),added=new),open('state.json','w'),indent=1)
shutil.rmtree(W,ignore_errors=True); flag('changed','true'); flag('summary',f'{n} monsters, newest No. {top}, data from {date}')
