import json,re,pykakasi,names,unicodedata
T={}
for l in open('tr.txt'):
    for p in l.strip('\n').split('|'):
        if '=' in p: a,b=p.split('=',1);T.setdefault(a,b)
D=names.D; J=names.J
K=pykakasi.kakasi(); jp=names.jp
# katakana words the game already has in English, learned from two-part names
def rom(s):
    s=unicodedata.normalize('NFKC',s)
    return ' '.join(w['hepburn'].capitalize() for w in K.convert(s) if w['hepburn'].strip())
FORCE={'ロック':'Rock','パーカー':'Hoodie','希石':'Gem','お供たち':'Companions','櫛':'Comb','火を束ねる精霊王':'Spirit King of Fire','水を束ねる精霊王':'Spirit King of Water','風を束ねる精霊王':'Spirit King of Wind','光を束ねる精霊王':'Spirit King of Light','闇を束ねる精霊王':'Spirit King of Dark','ヒートロッド':'Heat Rod'}
keys=sorted(T,key=len,reverse=True)
R=re.compile('|'.join(map(re.escape,keys)))
def seg(s,d=0):
    if s in FORCE: return FORCE[s]
    if s in D and not (len(s)<2 and s in T): return D[s]
    if s in T: return T[s].strip()
    m=re.match(r'^(.*?)の?(?:単行本)?(第?\d+)巻(?:【(.*))?$',s)
    if m and m[1]: return seg(m[1])+' Vol. '+m[2].strip('第')+(f' ({seg(m[3].strip("】"))})' if m[3] else '')
    for m in reversed(list(re.finditer('の',s))):
        a,b=s[:m.start()],s[m.end():]
        if a and b and (a in T or a in D) : 
            A=seg(a); return (A+' ' if T.get(a,'').endswith(' ') else A+("' " if A.endswith('s') else "'s "))+seg(b)
    out='';i=0
    for m in R.finditer(s):
        if m.start()>i: out+=part(s[i:m.start()])
        out+=T[m.group()] if T[m.group()].endswith(' ') else T[m.group()]+' '; i=m.end()
    if i<len(s): out+=part(s[i:])
    return re.sub(r"\s+('s|[)\]】])",r'\1',re.sub(r'\s+',' ',out)).strip()
def part(p):
    if p in('の',): return 'of '
    if p.startswith('の') : return "'s "+(part(p[1:]) if len(p)>1 else '')
    if not jp.search(p): return unicodedata.normalize('NFKC',p)+' '
    return rom(p)+' '
def name(c):
    if c['id']==8125: return 'Black Jack Vol. 1'
    n=c['name'].replace('ヒート・ロッド','ヒートロッド').replace('ロック・リー','ロック リー')
    if n=='ロック リー': return 'Rock Lee'
    if n in D: return D[n]
    b=J[c['evoBaseId']] if c['evoBaseId']!=c['id'] else None
    if b and n.startswith(b['name']+'の'):
        A=name(b); return A+"'s "+seg(n[len(b['name'])+1:])
    p=[seg(x) for x in n.split('・')]
    r=', '.join(p) if len(p)==2 and len(n)>9 else ' '.join(p)
    return re.sub(r'[【〈]','(',re.sub(r'[】〉]',')',r)).replace('( ','(').strip()
out={i:name(J[i]) for i in json.load(open('miss.json'))}
json.dump(out,open('names_en.json','w'),ensure_ascii=False)
if __name__=='__main__':
    import random; ids=list(out); print('still JP',[ (i,out[i]) for i in ids if jp.search(out[i])][:20])
    for i in ids[-110:]+ids[-330:-110:4]+ids[:900:22]: print(i,J[i]['name'],'→',out[i])
