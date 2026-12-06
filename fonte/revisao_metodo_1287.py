import math,json
def power(odds):
    q=[1/o for o in odds]; lo,hi=0.3,3.0
    for _ in range(80):
        k=(lo+hi)/2
        if sum(x**k for x in q)>1: lo=k
        else: hi=k
    p=[x**((lo+hi)/2) for x in q]; t=sum(p); return [x/t for x in p]
cov=lambda p,k: sum(p['1X2'.index(c)] for c in k)
def duplo(p,thr,modo):
    o=sorted(range(3),key=lambda i:-p[i]); a,b,c=o
    if modo=='sempreX' and a!=1: b=1
    elif modo=='quase' and p[b]-p[c]<=thr and c==1: b=1
    return ''.join(ch for ch in '1X2' if ch in ('1X2'[a],'1X2'[b]))
def otimo(P,d,t,thr=0,modo='puro'):
    est={(0,0):(1.0,[])}
    for p in P:
        o=sorted(range(3),key=lambda i:-p[i]); novo={}
        for (dd,tt),(v,ch) in est.items():
            for pal,a,b in (('1X2'[o[0]],0,0),(duplo(p,thr,modo),1,0),('1X2',0,1)):
                k=(dd+a,tt+b)
                if k[0]>d or k[1]>t: continue
                nv=v*cov(p,pal)
                if k not in novo or nv>novo[k][0]: novo[k]=(nv,ch+[pal])
        est=novo
    return est[(d,t)]
f=lambda s: float(s.replace(',','.'))
O=[l.split() for l in """2,07 2,90 4,42
1,13 10,47 19,10
2,05 3,76 3,41
4,41 3,72 1,86
2,78 3,59 2,55
2,22 3,26 3,65
4,09 4,50 1,72
3,36 3,40 2,21
2,00 3,85 3,69
1,59 4,02 5,44
2,05 3,61 3,56
1,97 3,69 3,72
2,55 3,40 2,71
2,14 3,83 3,30
1,40 5,75 6,69
5,93 5,21 1,48
3,94 3,78 1,94
2,29 3,97 2,93
1,61 4,55 5,23
1,33 5,68 9,38
1,68 4,33 4,80
1,71 3,83 4,64
2,24 3,98 2,78
1,91 3,64 3,69
2,14 3,53 3,17
4,32 3,62 1,81
1,88 3,88 3,69
1,48 4,52 5,71
7,41 3,34 1,60
3,40 4,03 1,97
1,15 10,25 14,26
2,26 3,21 3,62
2,10 3,54 3,67
2,37 3,40 3,02
1,72 3,79 4,81
2,04 4,03 3,42
4,97 4,68 1,61
3,54 3,53 2,08
1,45 4,72 7,43
2,51 2,96 3,40
1,22 6,99 13,57
1,68 4,36 4,78""".split('\n')]
P=[power([f(x) for x in o]) for o in O]
REG="1X 1 1 2 1X2 1X 1X2 X2 12 1 1 1 1 1 1 2 X2 12 1 1 1 1 12 1X 12 X2 12 1 X2 12 1 1X 1X 12 1 12 2 2 1 1X 1 1".split()
RES="1 2 2 X 2 X X 2 X 1 1 1 2 2 1 2 X 1 1 1 1 X 1 1 1 2 1 1 2 X 1 X 1 X 2 X X X 1 2 1 2".split()
n=len(P); print('jogos',n)
print('empate: previsto %.1f%% | saiu %.1f%% (%d de %d)'%(100*sum(p[1] for p in P)/n,100*RES.count('X')/n,RES.count('X'),n))
print('favorito (mais provável): previsto %.1f%% | saiu %.1f%%'%(100*sum(max(p) for p in P)/n,100*sum(1 for p,r in zip(P,RES) if '1X2'[p.index(max(p))]==r)/n))
# faixas de equilíbrio
for lo,hi in ((0,.45),(.45,.6),(.6,1)):
    I=[i for i,p in enumerate(P) if lo<=max(p)<hi]
    print('favorito entre %d%% e %d%%: %d jogos | empate previsto %.0f%%, saiu %.0f%% | favorito previsto %.0f%%, saiu %.0f%%'%(lo*100,hi*100,len(I),100*sum(P[i][1] for i in I)/len(I),100*sum(RES[i]=='X' for i in I)/len(I),100*sum(max(P[i]) for i in I)/len(I),100*sum('1X2'[P[i].index(max(P[i]))]==RES[i] for i in I)/len(I)))
fmt={0:(4,2),1:(7,0),2:(7,0)}
for nome,kw in (('registrado',None),('método puro',dict(modo='puro')),('quase empate ≤5pt leva X',dict(modo='quase',thr=.05)),('quase ≤8pt leva X',dict(modo='quase',thr=.08)),('duplo sempre com X',dict(modo='sempreX'))):
    tot=[];ch=[]
    for c in range(3):
        Pc=P[c*14:(c+1)*14]; Rc=RES[c*14:(c+1)*14]
        pk=REG[c*14:(c+1)*14] if kw is None else otimo(Pc,*fmt[c],**kw)[1]
        tot.append(sum(r in k for r,k in zip(Rc,pk))); ch.append(round(1/math.prod(cov(p,k) for p,k in zip(Pc,pk))))
        if c==2 and kw: print('   1287',' '.join(pk))
    print('%-28s pontos 1285/1286/1287: %s | chance de 14: 1 em %s'%(nome,tot,ch))
