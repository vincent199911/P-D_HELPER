"""Turns Puzzle & Dragons skill numbers into plain English lines, search tags and team maths."""
from collections import defaultdict
AT=['Fire','Water','Wood','Light','Dark']; ORB=AT+['Heart','Jammer','Poison','Lethal Poison','Bomb']
TY={0:'Evo Material',1:'Balanced',2:'Physical',3:'Healer',4:'Dragon',5:'God',6:'Attacker',7:'Devil',8:'Machine',9:'Protected',12:'Awaken Material',14:'Enhance Material',15:'Redeemable'}
bits=lambda n:[i for i in range(32) if (n or 0)>>i&1]
def join(l,w='&'):
    l=list(l); return l[0] if len(l)==1 else (', '.join(l[:-1])+f' {w} '+l[-1] if l else '')
def num(x):
    return f'{x:,.2f}'.rstrip('0').rstrip('.') if isinstance(x,float) else f'{x:,}'
def x(m): return num((m or 0)/100)+'x'
def big(n):
    return num(n/1e9)+' billion' if n>=1e9 else num(n/1e6)+' million' if n>=1e6 else num(n)
def tn(t): return f'{t} turn'+('' if t==1 else 's')
def orbs(m,w='&'):
    b=[i for i in bits(m) if i<10]
    if len(b)==10: return 'all'
    return join([ORB[i] for i in b],w)
SP=['this card','the leader','the friend leader','the subs']; SP2=['the card to the right','the card to the left','this card']
def who(b,L):
    s=[L[i] for i in bits(b) if i<len(L)]
    if L is SP and set(s)>={'this card','the leader','the friend leader','the subs'} or (L is SP and {'the leader','the friend leader','the subs'}<=set(s)): return 'all cards'
    if L is SP2 and set(s)=={'the card to the right','the card to the left'}: return 'both neighbours'
    if L is SP2 and len(s)==3: return 'this card & both neighbours'
    return join(s)
def grp(a,t):
    p=[]
    if (a or 0)&31==31: return 'all cards'
    if a: p.append(join([AT[i] for i in bits(a) if i<5]) +' cards')
    if t: p.append(join([TY.get(i,'?') for i in bits(t)])+' types')
    return ' and '.join(p) or 'all cards'
ROW=['top row','2nd row from top','middle row','2nd row from bottom','bottom row']; COL=['leftmost column','2nd column from left','3rd column from left','3rd column from right','2nd column from right','rightmost column']
class Dec:
    def __init__(s,skills,awk,name): s.S=skills; s.A=awk; s.name=name; s.unk=defaultdict(int)
    def aw(s,l): 
        c=defaultdict(int)
        for a in l: c[a]+=1
        return join([s.A.get(a,f'Awakening {a}')+(f' x{n}' if n>1 else '') for a,n in c.items()])
    # ---------- active skills ----------
    def active(s,i):
        R={'l':[],'t':set(),'aw':[],'to':[],'i':[]}; s._a(i,R,R['l'],0); 
        return R
    def _a(s,i,R,out,d,cond=''):
        k=s.S[i]; t=k['type']; p=k['params']; g=lambda n,z=0:(p[n] if n<len(p) and p[n] is not None else z); T=R['t'].add
        def o(line,*tags):
            line=cond+line if cond else line; out.append(line); [T(q) for q in tags]; R['i']+=[(q,line) for q in tags]
        if t==116 or t==138:
            c=cond
            for q in p:
                w=s._cond(s.S[q])
                if w: c=(cond+w); T('cond'); continue
                s._a(q,R,out,d+1,c)
            return
        w=s._cond(k)
        if w: return
        if t==0 and not p: return
        if t in(232,233):
            T('evolve')
            for n,q in enumerate(p):
                sub=[]; s._a(q,R,sub,d+1); cd=s.S[q]['initialCooldown']-max(0,s.S[q]['maxLevel']-1) if s.S[q]['initialCooldown'] else 0
                out.append(f'§Stage {n+1}'+(' (then loops to stage 1)' if t==233 and n==len(p)-1 else '')+(f' · {cd} turns' if cd>0 else '')); out+=sub
            return
        if t==118:
            T('random')
            for n,q in enumerate(p):
                sub=[]; s._a(q,R,sub,d+1); out.append('§Random outcome '+str(n+1)); out+=sub
            return
        if t==248:
            T('delayed')
            for q in p[1:]: s._a(q,R,out,d+1,cond+f'After {tn(p[0])}: ')
            return
        f=lambda:f' for {tn(g(0))}'
        if t==0: o(f'Deals {x(g(1))} ATK as {AT[g(0)]} damage to all enemies','dmg')
        elif t==1: o(f'Deals {big(g(1))} {AT[g(0)]} damage to all enemies','dmg')
        elif t==2: o(f'Deals {x(g(0))} ATK damage to 1 enemy','dmg')
        elif t==3: o((f'Takes no damage' if g(1)>=100 else f'Reduces damage taken by {g(1)}%')+f(),'shield',*(['invuln'] if g(1)>=100 else []))
        elif t==4: o(f'Poisons all enemies ({x(g(0))} ATK each turn)','poison')
        elif t==5: o(f'Move orbs freely for {g(0)} seconds','ctw')
        elif t==6: o(f"Cuts all enemies' current HP by {g(0)}%",'gravity')
        elif t==7: o(f"Heals {x(g(0))} this card's RCV",'heal')
        elif t==8: o(f'Heals {big(g(0))} HP','heal')
        elif t==9: o(f'Changes {ORB[g(0)]} orbs to {ORB[g(1)]}','change',f'mk{g(1)}')
        elif t==10: o('Replaces all orbs','refresh')
        elif t in(18,): o(f'Delays enemies for {tn(g(0))}','delay')
        elif t==19: o((f"Ignores enemy defence" if g(1)>=100 else f"Cuts enemy defence by {g(1)}%")+f(),'def')
        elif t==20:
            o(f'Changes {ORB[g(0)]} orbs to {ORB[g(1)]}; {ORB[g(2)]} orbs to {ORB[g(3)]}','change',f'mk{g(1)}',f'mk{g(3)}')
        elif t==21: o((f'Takes no {AT[g(1)]} damage' if g(2)>=100 else f'Reduces {AT[g(1)]} damage by {g(2)}%')+f(),'shield')
        elif t in(35,115):
            m,h=(g(0),g(1)) if t==35 else (g(1),g(2)); o(f'Deals {x(m)} ATK damage to 1 enemy and heals {h}% of it','dmg','heal')
        elif t==37: o(f'Deals {x(g(1))} ATK as {AT[g(0)]} damage to 1 enemy','dmg')
        elif t==42: o(f'Deals {big(g(2))} {AT[g(1)]} damage to {AT[g(0)]} enemies','dmg')
        elif t==50 or t==90:
            at=[g(1)] if t==50 else [g(1),g(2)]; m=g(2) if t==50 else g(3)
            A=[AT[q] for q in at if q<5]; 
            if A: o(f'{x(m)} ATK for {join(A)} cards'+f(),'atk')
            if 5 in at: o(f'{x(m)} RCV'+f(),'rcv' if m>=100 else 'neg')
        elif t in(88,92):
            q=[TY[g(1)]]+([TY[g(2)]] if t==92 else []); o(f'{x(g(2) if t==88 else g(3))} ATK for {join(q)} types'+f(),'atk')
        elif t==51: o('All attacks hit every enemy'+f(),'mass')
        elif t in(52,): o(f'Enhances {ORB[g(0)]} orbs','enh')
        elif t==91: o(f'Enhances {ORB[g(0)]} & {ORB[g(1)]} orbs','enh')
        elif t==140: o(f'Enhances {orbs(g(0))} orbs','enh')
        elif t in(55,188): o(f'Deals {big(g(0))} fixed damage to 1 enemy','true')
        elif t==56: o(f'Deals {big(g(0))} fixed damage to all enemies','true')
        elif t in(58,59): 
            r=x(g(1)) if g(1)==g(2) else f'{x(g(1))} to {x(g(2))}'
            o(f"Deals {r} ATK as {AT[g(0)]} damage to {'all enemies' if t==58 else '1 enemy'}",'dmg')
        elif t==60: o(f'Counterattacks for {x(g(1))} damage taken as {AT[g(2)]}'+f(),'counter')
        elif t==71:
            q=[a for a in p if a is not None and a>=0]; o(f"Changes the whole board to {join([ORB[a] for a in q])}",'board',*[f'mk{a}' for a in q])
        elif t in(84,85,86,87):
            tg='1 enemy' if t in(84,86) else 'all enemies'
            if t<86: a=(x(g(1)) if g(1)==g(2) else f'{x(g(1))} to {x(g(2))}')+' ATK as '+AT[g(0)]
            else: a=big(g(1))+' '+AT[g(0)]
            o(f'Deals {a} damage to {tg}; your HP falls to '+(f'{g(3)}% of current' if g(3) else '1'),'dmg','selfhp')
        elif t==93: o('Swaps this card with the leader','lswap')
        elif t==227: o('Swaps the leader with the rightmost sub','lswap')
        elif t==110: o(f"Deals {AT[g(1)]} damage to {'1 enemy' if g(0) else 'all enemies'}, {x(g(2))} ATK at full HP rising to {x(g(3))} at 1 HP",'dmg')
        elif t==117:
            if g(1): o(f"Heals {x(g(1))} this card's RCV",'heal')
            elif g(3): o('Heals to full HP' if g(3)>=100 else f'Heals {g(3)}% of max HP','heal')
            elif g(2): o(f'Heals {big(g(2))} HP','heal')
            if g(0): o('Clears all bind' if g(0)>=99 else f'Clears {tn(g(0))} of bind','bind')
            if g(4): o('Clears all awoken bind' if g(4)>=99 else f'Clears {tn(g(4))} of awoken bind','abind')
        elif t==126:
            n=f'{g(1)}' if g(1)==g(2) else f'{g(1)}-{g(2)}'; h=[a for a in bits(g(0)) if a>5]
            o(f'{orbs(g(0))} orbs {"" if g(3)<100 else "always "}fall more often (+{g(3)}%) for {n} turn'+('' if n=='1' else 's'),'skyfall',*(['jamfall'] if h else []))
        elif t in(127,128):
            N=COL if t==127 else ROW
            for q in range(0,len(p),2):
                if q+1<len(p) and p[q]: o(f"Turns the {join([N[b] for b in bits(p[q]) if b<len(N)])} into {orbs(p[q+1])}",'col' if t==127 else 'row',*[f'mk{a}' for a in bits(p[q+1])])
        elif t==132:
            if g(1): o(('+' if g(1)>0 else '-')+f'{num(abs(g(1))/10)} seconds move time'+f(),'time' if g(1)>0 else 'neg')
            else: o(f'{x(g(2))} move time'+f(),'time' if g(2)>=100 else 'neg')
        elif t in(141,208):
            for q in range(0,len(p),3):
                c,to,ex=(p[q:q+3]+[0,0])[:3]
                if not c: continue
                ex=ex&~to; b=bits(to); o(f"Creates {c} {orbs(to)} orb"+('' if c==1 and len(b)==1 else 's')+(' each' if len(b)>1 else '')+(f" (not over {orbs(ex,'or')})" if ex and ex<1023-to else ''),'create',*[f'mk{a}' for a in b])
        elif t==142: o(f'This card becomes {AT[g(1)]}'+f(),'selfattr')
        elif t==274: (lambda w:o(f"{w[0].upper()+w[1:]} become{'' if '&' in w or w in('the subs','all cards','both neighbours') else 's'} {AT[g(1)]}"+f(),'selfattr'))(join([z for z in((who(g(2)&15,SP) if g(2)&15 else ''),(who(g(2)>>4,SP2) if g(2)>>4 else '')) if z]))
        elif t in(143,144):
            if t==143: o(f'Deals {x(g(0))} team HP as {AT[g(1)]} damage to all enemies','dmg')
            else: o(f"Deals {x(g(1))} the team's {join([AT[b] for b in bits(g(0)) if b<5]) if g(0)&31!=31 else 'total'} ATK as {AT[g(3)]} damage to {'1 enemy' if g(2) else 'all enemies'}",'dmg')
        elif t==145: o(f'Heals {x(g(0))} team RCV','heal')
        elif t==146: o(f"Charges other cards' skills by {g(0) if not g(1) or g(1)==g(0) else f'{g(0)}-{g(1)}'} turn"+('' if g(0)==1 and g(1,1)in(0,1) else 's'),'haste')
        elif t==218: o(f"Sets other cards' skills back {tn(g(0))}",'neg')
        elif t==152: o(f"Locks {'all' if g(1)>=42 and g(0)&1023==1023 else (orbs(g(0)) if g(1)>=42 else str(g(1))+' '+(orbs(g(0)) if g(0)&1023!=1023 else 'random'))} orbs",'lock')
        elif t in(153,): o(f'All enemies become {AT[g(0)]}','enattr')
        elif t==224: o(f'All enemies become {AT[g(1)]}'+f(),'enattr')
        elif t==154: o(f'Changes {orbs(g(0))} orbs to {orbs(g(1))}','change',*[f'mk{a}' for a in bits(g(1))])
        elif t==156:
            a=s.aw([q for q in p[1:4] if q]); m=g(5)
            if g(4)==1: o(f'Heals {x(m)} RCV for each {a} on the team','heal')
            elif g(4)==2: o(f'+{m-100}% ATK for each {a} on the team'+f(),'atk')
            else: o(f'Reduces damage by {m}% for each {a} on the team'+f(),'shield')
        elif t in(168,231):
            a=s.aw([q for q in (p[1:7] if t==168 else p[1:6]) if q]); at,rc=(g(7),0) if t==168 else (g(6),g(7))
            if at: o(f'+{at}% ATK for each {a} on the team'+f(),'atk')
            if rc: o(f'+{rc}% RCV for each {a} on the team'+f(),'rcv')
        elif t==228:
            if g(3): o(f'+{g(3)}% ATK for each of {grp(g(1),g(2))} on the team'+f(),'atk')
            if g(4): o(f'+{g(4)}% RCV for each of {grp(g(1),g(2))} on the team'+f(),'rcv')
        elif t==160: o(f'Adds {g(1)} combo'+('' if g(1)==1 else 's')+f(),'combo')
        elif t==161: o(f"Deals {g(0)}% of enemies' max HP",'gravity')
        elif t==261: o(f"Cuts 1 enemy's current HP by {g(0)}%",'gravity')
        elif t==276: o(f"Cuts enemy parts' HP by {g(0)}%",'part')
        elif t==172: o('Unlocks all orbs','unlock')
        elif t==173:
            if g(1): o('Ignores attribute absorb'+f(),'vattr')
            if g(2): o('Ignores combo absorb'+f(),'vcombo')
            if g(3): o('Ignores damage absorb'+f(),'vdmg')
        elif t==191: o('Pierces damage void'+f(),'vvoid')
        elif t==176:
            o(f'Creates a {ORB[g(5)]} pattern','shape',f'mk{g(5)}'); out.append('#'+','.join(str(g(q)) for q in range(6)))
        elif t==179:
            o((f'Heals {g(2)}% of max HP' if g(2) else f'Heals {big(g(1))} HP')+f' each turn for {tn(g(0))}','autoheal')
            if g(3): o('Clears all bind' if g(3)>=99 else f'Clears {tn(g(3))} of bind','bind')
            if g(4): o('Clears all awoken bind' if g(4)>=99 else f'Clears {tn(g(4))} of awoken bind','abind')
        elif t==180: o(f"{'All' if g(1)>=100 else str(g(1))+'% of'} new orbs fall enhanced"+f(),'enh')
        elif t==184: o('No skyfall combos'+f(),'nosky')
        elif t in(189,257):
            T('unlock');T('board');T('path'); o(f"Unlocks and changes the board to {'Fire, Water, Wood & Light' if t==189 else 'all 5 attributes & Heart'}, and shows a {3 if t==189 else 5}-combo path")
        elif t==190: o(f'Creates {g(1)} combo orbs','cdrop')
        elif t==262: o(f'Creates {g(0)} nail orbs','nail')
        elif t==195: o(f"Your HP falls to {str(g(0))+'% of current' if g(0) else '1'}",'selfhp')
        elif t==196: o('Clears all unmatchable orbs' if g(0)>=99 else f'Clears {tn(g(0))} of unmatchable orbs','unmatch')
        elif t==202: o(f'Transforms into {s.name(g(0))}','trans'); R['to'].append(g(0))
        elif t==236:
            q=list(dict.fromkeys(p)); o('Transforms at random into '+join([s.name(a) for a in q],'or'),'trans'); R['to']+=q
        elif t==205: o(f"{'All' if g(0) in(-1,1023) else orbs(g(0))} orbs fall locked for {tn(g(1))}",'lock')
        elif t in(207,249):
            c=g(7); 
            if t==207: o(f"Creates {f'{c} ' if c else ''}{'fast ' if g(1)<100 else ''}roulette space{'' if c==1 else 's'}"+f(),'roulette')
            else: o(f"Creates {f'{c} ' if c else ''}roulette space{'' if c==1 else 's'} ({orbs(g(1))} only)"+f(),'roulette')
        elif t==214: o('Your skills cannot be used'+f(),'neg')
        elif t==215: o(f'{orbs(g(1))} orbs cannot be matched'+f(),'neg')
        elif t==226: o(f'Nail orbs fall more often (+{g(1)}%)'+f(),'nail')
        elif t in(230,269): 
            w=who(g(1),SP if t==230 else SP2); o(f'{x(g(2))} ATK for {w}'+f(),'atk')
        elif t==237: o(f'{x(g(1))} max HP'+f(),'hp' if g(1)>=100 else 'neg')
        elif t==238: o(f'Creates a {g(1)}x{g(2)} cloud'+f(),'neg')
        elif t==239: o('Tapes part of the board (orbs there cannot move)'+f(),'neg')
        elif t==241: o(f'Damage cap {big(g(1)*10**8)} for this card'+f(),'cap')
        elif t in(258,266): o(f'Damage cap {big(g(1)*10**8)} for {who(g(2),SP if t==258 else SP2)}'+f(),'cap')
        elif t==263: o(f'Damage cap {big(g(1)*10**8)} for {grp(g(2),g(3))}'+f(),'cap')
        elif t==243: o(f'Thorn orbs fall for {tn(g(0))} (+{g(3)}%, each matched costs {g(2)}% HP)','neg')
        elif t==244: 
            z={1:'7x6',2:'5x4',3:'6x5'}.get(g(1),'6x5'); o(f'Board becomes {z}'+f(),'b'+z)
        elif t in(246,247):
            c=f'{g(1)}+ combos' if t==246 else f'{g(2)}+ of {orbs(g(1))}'; o(f'Move orbs freely for {g(0)} seconds; {c} raises this card\'s damage cap to {big((g(2) if t==246 else g(3))*10**8)}','ctw','cap')
        elif t==250:
            if p: o('Gives this card '+s.aw(p),'grant'); R['aw']+=p
            o('Weapon disappears after use','vanish')
        elif t==251: o('Orbs become super blind'+f(),'neg')
        elif t==253: o('Shows upcoming skyfall orbs'+f(),'foresee')
        elif t in(259,272):
            n=g(0)/100 if t==259 else g(0); n=max(n,.01); o(f"Breaks {num(float(n))} enemy shield"+('' if n==1 else 's'),'break')
        elif t==267: o('This card is bound'+f(),'neg')
        elif t==268: o(f"Can be used {g(0)} time"+('' if g(0)==1 else 's')+' per dungeon','limit')
        elif t==273: o('Fixed starting position for orb movement'+f(),'neg')
        elif t==277: o(f"Destroys {orbs(g(0))} orbs",'destroy')
        elif t==278: o('Ignores super gravity'+f(),'vgrav')
        elif t==282: o(f'Analyses the enemies ({g(0)}%)','analyse')
        elif t==1000: o('Affects opponents in versus modes','versus')
        elif t==260: pass
        else: s.unk[('A',t)]+=1; o(f'New effect, not in English yet. See the Japanese text','other')
    def _cond(s,k):
        t=k['type'];p=k['params']; g=lambda n,z=0:(p[n] if n<len(p) else z)
        if t==225:
            a,b=g(0),g(1,100); return (f'If HP is {b}% or less: ' if not a else f'If HP is {a}% or more: ' if b>=100 or not b else f'If HP is {a}-{b}%: ')
        if t==234: a,b=g(0),g(1); return f'From battle {a} on: ' if not b else (f'Up to battle {b}: ' if not a else f'Battles {a}-{b}: ')
        if t==255: a,b=g(1),g(2); return f"If {a} or more {orbs(g(0))} orbs are on the board: " if a else f"If {b} or fewer {orbs(g(0))} orbs are on the board: "
        if t==275: 
            q=g(0); d={1:f'{orbs(g(1))} skyfall boost' if g(1) else 'a skyfall boost',2:'enhanced-orb skyfall',7:f'a {AT[g(1)] if g(1)<5 else "RCV"} boost',8:f'a {TY.get(g(1),"type")} type boost'}.get(q,'a certain buff'); return f'While {d} is active: '
        if t==279: return f'If the enemy is {join([AT[b] for b in bits(g(0)) if b<5],"or")}: '
    # ---------- leader skills: lines + maths clauses ----------
    def leader(s,i):
        L=[];C=[];s._l(i,L,C); return {'l':L,'c':C}
    def _l(s,i,L,C):
        k=s.S[i];t=k['type'];p=k['params'];g=lambda n,z=0:(p[n] if n<len(p) and p[n] is not None else z)
        def add(cond='',a=0,ty=0,hp=0,atk=0,rcv=0,sh=0,sa=31,co=0,fx=0,mx=None,each=False,pre='',kind=''):
            hp,atk,rcv=[(q if q and q!=100 else 0) for q in(hp,atk,rcv)]
            e=[]; st=defaultdict(list)
            for n,v in(('HP',hp),('ATK',atk),('RCV',rcv)):
                if v: st[v].append(n)
            for v,n in st.items(): e.append(f"{x(v)} {join(n)}")
            tgt='' if not (a or ty) or (a&31)==31 else f' for {grp(a,ty)}'
            s1=', '.join(e)+(tgt if e else '')
            if mx: s1+=f' (up to {x(mx)} ATK)' if mx!=atk else ''
            ex=[]
            if sh: ex.append(f"{sh}% less damage"+('' if (sa or 31)&31==31 else f" from {join([AT[b] for b in bits(sa) if b<5])} enemies"))
            if co: ex.append(f'+{co} combo'+('' if co==1 else 's'))
            if fx: ex.append(f'{big(fx)} fixed damage')
            body=', '.join([q for q in[s1]+ex if q])
            if not body: return
            L.append(pre+(f'{cond}: {body}' if cond else body[0].upper()+body[1:]))
            c={}
            for n,v in(('n',cond),('a',a&31 if (a&31)!=31 else 0),('t',0 if (a&31)==31 else ty),('h',hp),('k',mx or atk),('r',rcv),('s',sh),('sa',sa&31 if (sa or 31)&31!=31 else 0),('c',co),('f',fx),('e',int(each)),('y',kind)):
                if v: c[n]=v
            C.append(c)
        F=lambda *b:sum(1<<q for q in set(b) if q>=0)
        hpc=lambda lo,hi:('At full HP' if lo>=100 else f'HP {hi}% or less' if lo<=0 else f'HP {lo}% or more' if hi>=100 else f'HP {lo}-{hi}%')
        def multi(l): # attribute list with heart
            c=defaultdict(int)
            for q in l: c[q]+=1
            return join([(ORB[a] if n==1 else f'{n} {ORB[a]} combos') for a,n in c.items()])
        def mc(l,m): 
            f=[b for q in l for b in bits(q)[:1]] if all(len(bits(q))==1 for q in l) else None
            if f is None: return f'{m}+ of '+' / '.join(orbs(q) for q in l)
            return ('Match '+multi(f)) if m>=len(f) else f'Match {m}+ of {multi(f)}'
        ats=lambda f,m:('Match '+('all 5 attributes + Heart' if f&63==63 and m>=6 else orbs(f)) if m>=len(bits(f)) and (f&31!=31 or m>5) else f"Match {m}+ "+('attributes' if f&31==31 and not f&32 else 'colours (with Heart)' if f&63==63 else f'of {orbs(f)}'))
        lk=lambda f,n:f"{n}+ connected {'' if f&1023==1023 else orbs(f,'or')+' '}orbs"
        if t in(138,116): [s._l(q,L,C) for q in p]; return
        if t==0 or t==260: return
        S=lambda *q:{'atk' if z==1 else 'rcv':g(-1) or p[-1] for z in q if z in(1,2)}
        if t==11: add(a=F(g(0)),atk=g(1))
        elif t==12: L.append(f'Bonus attack of {x(g(0))} ATK whenever you match')
        elif t==13: L.append(f'Heals {x(g(0))} RCV whenever you match'); 
        elif t==14: L.append(f'May survive a fatal hit when HP is above {g(0)}%')
        elif t==15: L.append(('+' if g(0)>=0 else '-')+f'{num(abs(g(0))/100)} seconds move time'); C.append({'m':g(0)/100})
        elif t==16: add(sh=g(0))
        elif t in(17,36): add(sh=p[-1],sa=F(*p[:-1]))
        elif t in(22,): add(ty=F(g(0)),atk=g(1))
        elif t==23: add(ty=F(g(0)),hp=g(1))
        elif t==24: add(ty=F(g(0)),rcv=g(1))
        elif t==26: add(atk=g(0))
        elif t==28: add(a=F(g(0)),atk=g(1),rcv=g(1))
        elif t==29: add(a=F(g(0)),hp=g(1),atk=g(1),rcv=g(1))
        elif t==30: add(ty=F(g(0),g(1)),hp=g(2))
        elif t==31: add(ty=F(g(0),g(1)),atk=g(2))
        elif t==33: L.append('Drum sound when orbs move')
        elif t==38: add(hpc(100,100) if g(0)>=100 else f'HP {g(0)}% or less',sh=g(2))
        elif t==43: add(hpc(g(0),100),sh=g(2))
        elif t==39: add(f'HP {g(0)}% or less',**S(g(1),g(2)))
        elif t==44: add(hpc(g(0),100),**S(g(1),g(2)))
        elif t==40: add(a=F(g(0),g(1)),atk=g(2))
        elif t==41: L.append(f'{g(0)}% chance to counterattack for {x(g(1))} as {AT[g(2)]}')
        elif t==45: add(a=F(g(0)),hp=g(1),atk=g(1))
        elif t==46: add(a=F(g(0),g(1)),hp=g(2))
        elif t==48: add(a=F(g(0)),hp=g(1))
        elif t==49: add(a=F(g(0)),rcv=g(1))
        elif t in(53,54,148,264,265): L.append(f"{x(g(0))} {dict([(53,'egg drop rate'),(54,'coins'),(148,'rank EXP'),(264,'plus points'),(265,'part break drops')])[t]} as leader")
        elif t==61:
            n=g(1)+g(4); add(ats(g(0),g(1)),atk=g(2),mx=g(2)+g(3)*g(4) if g(4) and g(3) else None,kind='multi')
        elif t==62: add(ty=F(g(0)),hp=g(1),atk=g(1))
        elif t==63: add(ty=F(g(0)),hp=g(1),rcv=g(1))
        elif t==64: add(ty=F(g(0)),atk=g(1),rcv=g(1))
        elif t==65: add(ty=F(g(0)),hp=g(1),atk=g(1),rcv=g(1))
        elif t==66: add(f'{g(0)}+ combos',atk=g(1))
        elif t==67: add(a=F(g(0)),hp=g(1),rcv=g(1))
        elif t in(69,73,75,76):
            m=g(2); add(a=F(g(0)),ty=F(g(1)),atk=m,hp=m if t in(73,76) else 0,rcv=m if t in(75,76) else 0)
        elif t in(77,79): add(ty=F(g(0),g(1)),atk=g(2),hp=g(2) if t==77 else 0,rcv=g(2) if t==79 else 0)
        elif t in(94,96): add(f'HP {g(0)}% or less' if t==94 else hpc(g(0),100),a=F(g(1)),**S(g(2),g(3)))
        elif t in(95,97): add(f'HP {g(0)}% or less' if t==95 else hpc(g(0),100),ty=F(g(1)),**S(g(2),g(3)))
        elif t==98: add(f'{g(0)}+ combos',atk=g(1),mx=g(1)+g(2)*max(0,g(3)-g(0)))
        elif t==100: add('When a skill is used',**S(g(0),g(1)))
        elif t==101: add(f'Exactly {g(0)} combos',atk=g(1))
        elif t==103: add(f'{g(0)}+ combos',**S(g(1),g(2)))
        elif t==104: add(f'{g(0)}+ combos',a=g(1),**S(g(2),g(3)))
        elif t==105: add(atk=g(1),rcv=g(0))
        elif t==106: add(hp=g(0),atk=g(1))
        elif t==107: add(hp=g(0)); add(a=g(1),atk=g(2)) if g(1) else 0
        elif t==108: add(hp=g(0)); add(ty=F(g(1)),atk=g(2))
        elif t==109: add(lk(g(0),g(1)),atk=g(2))
        elif t==111: add(a=F(g(0),g(1)),hp=g(2),atk=g(2))
        elif t==114: add(a=F(g(0),g(1)),hp=g(2),atk=g(2),rcv=g(2))
        elif t in(119,159): add(lk(g(0),g(1)),atk=g(2),mx=g(2)+g(3)*max(0,g(4)-g(1)) if g(3) and g(4) else None)
        elif t==121: add(a=g(0),ty=g(1),hp=g(2),atk=g(3),rcv=g(4))
        elif t in(122,123): add(f'HP {g(0)}% or less' if t==122 else hpc(g(0),100),a=g(1),ty=g(2),atk=g(3),rcv=g(4))
        elif t==124: 
            l=[q for q in p[:5] if q]; add(mc(l,g(5)),atk=g(6),mx=g(6)+g(7)*(len(l)-g(5)) if g(7) else None)
        elif t==125: add('With '+join([s.name(q) for q in p[:5] if q])+' on the team',hp=g(5),atk=g(6),rcv=g(7))
        elif t==129: add(a=g(0),ty=g(1),hp=g(2),atk=g(3),rcv=g(4)); add(sh=g(6),sa=g(5)) if g(6) else 0
        elif t in(130,131):
            h=f'HP {g(0)}% or less' if t==130 else hpc(g(0),100); add(h,a=g(1),ty=g(2),atk=g(3),rcv=g(4)); add(h,sh=g(6),sa=g(5)) if g(6) else 0
        elif t==133: add('When a skill is used',a=g(0),ty=g(1),atk=g(2),rcv=g(3))
        elif t==136: add(a=g(0),hp=g(1),atk=g(2),rcv=g(3)); add(a=g(4),hp=g(5),atk=g(6),rcv=g(7))
        elif t==137: add(ty=g(0),hp=g(1),atk=g(2),rcv=g(3)); add(ty=g(4),hp=g(5),atk=g(6),rcv=g(7))
        elif t==139:
            add(f'HP {g(2)}% or less' if g(3) else hpc(g(2),100),a=g(0),ty=g(1),atk=g(4))
            if g(7): add(f'HP {g(5)}% or less' if g(6) else hpc(g(5),100),a=g(0),ty=g(1),atk=g(7))
        elif t==149: add('Match exactly 4 Heart orbs',rcv=g(0))
        elif t==150: add('5 connected orbs with an enhanced one',atk=g(1))
        elif t in(151,209): add('Heart cross',atk=g(0) if t==151 else 0,rcv=g(1) if t==151 else 0,sh=g(2) if t==151 else 0,co=g(0) if t==209 else 0)
        elif t==155: add('In multiplayer',a=g(0),ty=g(1),hp=g(2),atk=g(3),rcv=g(4))
        elif t==157:
            for q in range(0,6,2):
                if g(q+1): add(f'Each {ORB[g(q)]} cross',atk=g(q+1),each=True)
        elif t==158: L.append(f'Only {g(0)}+ connected orbs can be matched'); add(a=g(1),ty=g(2),atk=g(3),hp=g(4),rcv=g(5))
        elif t in(162,186): L.append('7x6 board'); C.append({'b':1}); add(a=g(0),ty=g(1),hp=g(2),atk=g(3),rcv=g(4)) if t==186 else 0
        elif t==163: L.append('No skyfall combos'); add(a=g(0),ty=g(1),hp=g(2),atk=g(3),rcv=g(4)); add(sh=g(6),sa=g(5)) if g(6) else 0
        elif t==164: 
            l=[q for q in p[:4] if q]; z=g(7)*(len(l)-g(4)); add(mc(l,g(4)),atk=g(5),rcv=g(6),mx=g(5)+z if z else None)
        elif t==165: add(ats(g(0),g(1)),atk=g(2),rcv=g(3),mx=g(2)+g(4)*g(6) if g(6) and g(4) else None)
        elif t==166: add(f'{g(0)}+ combos',atk=g(1),rcv=g(2),mx=g(1)+g(3)*max(0,g(5)-g(0)))
        elif t==167: add(lk(g(0),g(1)),atk=g(2),rcv=g(3),mx=g(2)+g(4)*max(0,g(6)-g(1)))
        elif t==169: add(f'{g(0)}+ combos',atk=g(1),sh=g(2),mx=g(1)+g(3)*max(0,g(4)-g(0)) if g(3) and g(4) else None)
        elif t==170: add(ats(g(0),g(1)),atk=g(2),sh=g(3),mx=g(2)+g(4)*g(5) if g(4) and g(5) else None)
        elif t==171: 
            l=[q for q in p[:4] if q]; add(mc(l,g(4)),atk=g(5),sh=g(6),mx=g(5)+g(7)*(len(l)-g(4)) if g(7) else None)
        elif t==175: add('All subs from the same collab as the skill names',hp=g(3),atk=g(4),rcv=g(5))
        elif t==177:
            L.append('No skyfall combos'); add(a=g(0),ty=g(1),hp=g(2),atk=g(3),rcv=g(4))
            if g(6): add(f'{g(5)} or fewer orbs left',atk=g(6),mx=g(6)+g(7)*g(5) if g(7) else None)
        elif t==178: L.append(f'Move time fixed at {g(0)} seconds'); C.append({'mf':g(0)}); add(a=g(1),ty=g(2),hp=g(3),atk=g(4),rcv=g(5)); add(sh=g(7),sa=g(6)) if g(7) else 0
        elif t==182: add(lk(g(0),g(1)),atk=g(2),sh=g(3))
        elif t==183:
            if g(2): add(hpc(g(2),100),a=g(0),ty=g(1),atk=g(3),sh=g(4))
            if g(6) or g(7): add(f'HP {g(5) or g(2)}% or less',a=g(0),ty=g(1),atk=g(6),rcv=g(7))
        elif t==185: L.append(f'+{num(g(0)/100)} seconds move time'); C.append({'m':g(0)/100}); add(a=g(1),ty=g(2),hp=g(3),atk=g(4),rcv=g(5))
        elif t==192: add('Match '+' and '.join(lk(1<<b,g(1)) for b in bits(g(0))),atk=g(2),co=g(3))
        elif t==193: add(f"L shape of 5 {'' if g(0)&1023==1023 else orbs(g(0),'or')+' '}orbs",atk=g(1),rcv=g(2),sh=g(3))
        elif t in(220,221): add(f"L shape of 5 {'' if g(0)&1023==1023 else orbs(g(0),'or')+' '}orbs",co=g(1) if t==220 else 0,fx=g(1) if t==221 else 0)
        elif t==194: add(ats(g(0),g(1)),atk=g(2),co=g(3))
        elif t==197: L.append('Poison orbs do no damage')
        elif t==198:
            add(f'Heal {big(g(0))}+ HP with Hearts',atk=g(1),sh=g(2)); 
            if g(3): L.append(f'Heal {big(g(0))}+ HP with Hearts: clears {tn(g(3))} of awoken bind')
        elif t==199: add(ats(g(0),g(1)),fx=g(2))
        elif t==200: add(lk(g(0),g(1)),fx=g(2))
        elif t==201: add(mc([q for q in p[:4] if q],g(4)),fx=g(5))
        elif t==203: add('All subs are '+{0:'pixel evolutions',2:'reincarnated or super reincarnated'}.get(g(0),'a certain evolution'),hp=g(1),atk=g(2),rcv=g(3))
        elif t==206: add(mc([q for q in p[:5] if q],g(5)),co=g(6))
        elif t==210: add(f"Cross of {orbs(g(0),'or')}",sh=g(1),co=g(2))
        elif t==213: L.append(f'Gives {grp(g(0),g(1))} {s.aw(p[2:])}'); C.append({'g':p[2:],'a':g(0)&31,'t':g(1)})
        elif t==217: add(f'Team rarity totals {g(0)} or less',hp=g(1),atk=g(2),rcv=g(3))
        elif t==219: add(lk(g(0),g(1)),co=g(2))
        elif t==223: add(f'{g(0)}+ combos',fx=g(1))
        elif t==229:
            L.append(f'For each of {grp(g(0),g(1))} on the team: '+', '.join(f'+{v}% {n}' for n,v in(('HP',g(2)),('ATK',g(3)),('RCV',g(4))) if v)); C.append({'pa':g(0),'pt':g(1),'h':g(2),'k':g(3),'r':g(4)})
        elif t==235: 
            n=f'Each group of {g(1)}+' if g(1) else f'Each group of exactly {g(2)}'; add(n+(f' {orbs(g(0),"or")}' if g(0)&1023!=1023 else '')+' orbs',atk=g(3),sh=g(4),co=g(5),fx=g(6),rcv=g(7),each=True)
        elif t==245: add({-1:'All cards have different rarities',-2:'All cards have the same rarity'}.get(g(0),f'All cards are {g(0)}-star'),a=g(1),ty=g(2),hp=g(3),atk=g(4),rcv=g(5))
        elif t==254: L.append('Shows upcoming skyfall orbs')
        elif t==270: add(f'Use {g(0)}+ skills in a turn',atk=g(1),rcv=g(2))
        elif t in(271,285,280):
            A1=[27,48,60,78,126,22,23,24,25,26,79,80,81,0,0,73,74,75,76,77,20,82,133,134,135]; A2=[149,150,151,152,153,0,59,154]
            l=[g(0)] if t==280 else [ (A1 if t==271 else A2)[b] for b in bits(g(0)) if b<len(A1 if t==271 else A2)]
            add(('Each time ' if t==280 else '')+s.aw(l)+(' activate together' if len(l)>1 else ' activates'),atk=g(1),sh=g(2),co=g(3),fx=g(4),rcv=g(5),each=t==280)
        elif t==1000: L.append('Affects opponents in versus modes')
        else: s.unk[('L',t)]+=1; L.append(f'New effect, not in English yet. See the Japanese text')
