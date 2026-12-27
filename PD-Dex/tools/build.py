import json,re,sys,datetime,collections
sys.path.insert(0,'.')
from skill import *
J=json.load(open('ja.json'));S=json.load(open('sja.json'));EN={c['id']:c['name'] for c in json.load(open('en.json'))}
UN={int(k):v for k,v in json.load(open('names_en.json')).items()}
SEN=json.load(open('sen.json'))
same=lambda i:SEN[i]['type']==S[i]['type'] and SEN[i]['params']==S[i]['params']
JP=re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
src=open('jd.js').read(); A={int(a):b for a,b in re.findall(r"\[(\d+)\]: tp`\$\{'icon'\}([^`]+)`",src[src.index('awokens: {'):])}
for i,n in {17:'Enhanced Light Orbs',25:'Enhanced Light Rows',94:'Change Sub Attribute: Light',102:'Enhanced Light Orbs+',119:'Triple Enhanced Light Rows',62:'Create Combo Orbs',141:'Expert Multi-Match',105:'Skill Boost Minus'}.items(): A[i]=n
def name(i):
    if i in UN: return UN[i]
    n=EN.get(i,''); return n if n and not JP.search(n) and '*' not in n and not n.startswith('?') else J[i]['name']
D=Dec(S,A,name)

import skill as _sk
AMT={'cap':r'cap ([\d.,]+) (billion|million)|cap to ([\d.]+) billion','atk':r'^([\d.,]+)x','rcv':r'^([\d.,]+)x','hp':r'^([\d.,]+)x','time':r'^([\d.,]+)x','combo':r'^Adds (\d+)','shield':r'by (\d+)%','gravity':r'(\d+)%','part':r'(\d+)%','break':r'Breaks ([\d.]+)','heal':r'(\d+)% of max|to (full) HP','autoheal':r'(\d+)%','create':r'^Creates (\d+)','cdrop':r'(\d+)','nail':r'(\d+)','skyfall':r'\+(\d+)%'}
def inst(R):
    """{effect: [[turns, strength, line number], ...]} so each effect can be searched on its own"""
    d={}
    for t in R['t']: d[t]=[]
    for q,(t,l) in enumerate(R['i']):
        n=[k for k,x in enumerate(R['l']) if x==l]; same=sum(1 for z in R['i'][:q] if z==(t,l)); k=n[min(same,len(n)-1)] if n else -1
        x=l
        while True:
            y=re.sub(r'^(?:After \d+ turns?|If [^:]*|While [^:]*|From battle[^:]*|Up to battle[^:]*|Battles [^:]*): ','',x)
            if y==x: break
            x=y
        m=None
        if t in('bind','abind','unmatch'): m=re.search(r'Clears (all|\d+)',x); T=99 if m and m[1]=='all' else int(m[1]) if m else 0
        elif t in('delay','haste'): m=re.search(r'(?:for|by) (\d+)',x); T=int(m[1]) if m else 0
        else: m=re.findall(r'for (\d+)(?:-\d+)? turns?',x); T=int(m[-1]) if m else 0
        A=0; m=re.search(AMT[t],x) if t in AMT else None
        if m:
            g=next(z for z in m.groups() if z); A=100 if g=='full' else float(g.replace(',',''))
            if t=='cap' and m[2]=='million': A/=1000
            A=int(A) if A==int(A) else A
        if t=='shield' and 'no damage' in x or t=='shield' and re.match(r'Takes no',x): A=100
        d[t].append([T,A,k])
    return {t:v or [[0,0,-1]] for t,v in d.items()}
def mergeL(L):
    o=[]
    for l in L:
        if o and ': ' in l and ': ' in o[-1] and l.split(': ')[0]==o[-1].split(': ')[0]: o[-1]+=', '+l.split(': ',1)[1]
        else: o.append(l)
    return o
GOOD=[c for c in J if c['enabled'] and not c['isEmpty'] and c['id']<100000 and not re.match(r'[?*]{3}',c['name'])]
mons=[];sk={};ls={}
bybase=collections.defaultdict(list)
for c in GOOD:
    i=c['id'];a=c['activeSkillId'];l=c['leaderSkillId']
    if a and a not in sk:
        r=D.active(a)
        k=S[a]; cd0=k['initialCooldown']; cd=cd0-max(0,k['maxLevel']-1) if cd0 else 0
        if r['l']: 
            rec=[a,cd0,cd,r['l'],inst(r),'',[]]
            en=SEN[a]['name'] if a<len(SEN) and same(a) else ''; rec[5]=(en if en and not JP.search(en) and '*' not in en else k['name']); rec[6]=r['aw']; 
            sk[a]=rec
    if l and l not in ls:
        r=D.leader(l)
        if r['l']: ls[l]=[l,mergeL(r['l']),r['c']]
    tags=[t for t in c.get('otTags',[]) if t.isascii() and len(t)>1]
    fl=(1 if c['canAssist'] else 0)|(2 if 49 in c['awakenings'] else 0)|(4 if c['is8Latent'] else 0)|(8 if i in UN else 0)|(16 if c['isUltEvo'] else 0)
    mons.append([i,name(i),c['name'],fl,c['attrs'],c['types'],c['rarity'],c['maxLevel'],c['hp']['max'],c['atk']['max'],c['rcv']['max'],c['limitBreakIncr'],c['awakenings'],c['superAwakenings'],c.get('syncAwakening') or 0,a if a in sk else 0,l if l in ls else 0,c['collabId'],c['gachaGroupsFlag'],c['evoRootId'],' '.join(dict.fromkeys(tags)),c.get('henshinFrom') or [],[c['evoBaseId'],1 if c.get('isUltEvo') else 0,*[x for x in c['evoMaterials'] if x]] if c['evoBaseId'] and c['evoBaseId']!=i else 0])
def dump(f,rows): open('site/'+f,'w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rows)+'\n]\n')
dump('monsters.json',mons[::-1]); dump('skills.json',sk.values()); dump('leaders.json',ls.values())
dump('awk_names.json',[{str(k):v for k,v in A.items() if k}])
dump('version.json',[{'date':sys.argv[1] if len(sys.argv)>1 else ''}])
print(len(mons),len(sk),len(ls),dict(D.unk),[c for c in mons if JP.search(c[1])][:3])

c=collections.Counter(t for r in sk.values() for t in r[4]); print(c)
clean=lambda t:re.sub(r'\|[^|]*\|','',re.sub(r'\^[0-9a-z]+\^|\^p','',t)).replace('\n','')
def stages(i,d=0):
    k=S[i]; p=[q for q in k['params'] if isinstance(q,int) and 0<q<len(S)]
    if d>4: return []
    if k['type'] in(232,233,118):
        o=[]
        for n,q in enumerate(p):
            c=S[q]; cd=c['initialCooldown']-max(0,c['maxLevel']-1) if c['initialCooldown'] else 0
            if c['description']: o.append([f'結果{n+1}' if k['type']==118 else f'{n+1}段階目'+(f'（{cd}ターン）' if cd>0 else ''),clean(c['description'])])
        return o
    return [x for q in p for x in stages(q,d+1)] if k['type']==116 else []
dump('jp.json',[[i,clean(S[i]['description']),S[i]['name']]+([z] if (z:=stages(i)) else []) for i in list(sk)+list(ls) if S[i]['description']])
none=[r for r in sk.values() if not r[4]]; print('skills with no searchable effect:',len(none),none[:3]); print('skill names in English',sum(not JP.search(r[5]) for r in sk.values()))
import random; random.seed(3)
for r in random.sample(list(sk.values()),5): print(r)
