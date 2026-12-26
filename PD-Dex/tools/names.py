import json,re,collections
J=json.load(open('ja.json'));E=json.load(open('en.json'))
jp=re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
e={c['id']:c['name'] for c in E if c['enabled'] and not c['isEmpty'] and '*' not in c['name'] and '?' not in c['name'][:3] and not jp.search(c['name'])}
j={c['id']:c for c in J if c['enabled'] and not c['isEmpty'] and c['id']<100000 and '?' not in c['name'][:3] and '*' not in c['name']}
D=collections.defaultdict(collections.Counter)
for i,n in e.items():
    if i not in j: continue
    a=j[i]['name']; D[a][n]+=3
    A=re.split('・',a);B=n.split(', ')
    if len(A)==len(B)==2:
        D[A[0]][B[0]]+=1;D[A[1]][B[1]]+=1
D={k:v.most_common(1)[0][0] for k,v in D.items()}
json.dump(D,open('dict.json','w'),ensure_ascii=False)
miss=[c for i,c in j.items() if i not in e]
json.dump([c['id'] for c in miss],open('miss.json','w'))
if __name__=='__main__':
    print(len(miss)); left=collections.Counter(); 
    for c in miss:
        n=c['name']
        if n in D: continue
        w=49 in c['awakenings']; b=J[c['evoBaseId']]['name'] if w else ''
        if w and b and n.startswith(b+'の'): left['~'+n[len(b)+1:]]+=1; continue
        for s in n.split('・'):
            if s not in D: left[s]+=1
    print(len(left),sum(map(len,left)))
    print('|'.join(left))
