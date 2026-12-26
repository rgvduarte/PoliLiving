import json,math,urllib.request,urllib.parse
X,Y=-42990.4,26770.91
from consulta import q
r=q('PDM2014/Carta_Base'.split('/')[1],7,dict(xmin=X-110,ymin=Y-340,xmax=X+70,ymax=Y+170),'esriGeometryEnvelope',geo=True)
S=[[(a-X,b-Y) for a,b in c] for f in r['features'] for c in f['geometry']['paths'] if 'Eixo' in str(f['attributes'].get('layer'))]
k=lambda p:(round(p[0]),round(p[1])); print(len(S))
# caminho pelos eixos ligados, do ponto em frente ao lote para norte e para sul
import heapq,collections
G=collections.defaultdict(list)
for c in S:
    for a,b in zip(c,c[1:]): d=math.dist(a,b); G[k(a)].append((k(b),d)); G[k(b)].append((k(a),d))
o=min(G,key=lambda p:math.dist(p,(-43,-12)))
for n,al in (('norte',(-39,127)),('sul',(-37,-290))):
    t=min(G,key=lambda p:math.dist(p,al)); D={o:0}; P={}; H=[(0,o)]
    while H:
        d,u=heapq.heappop(H)
        if d>D[u]: continue
        for v,w in G[u]:
            if d+w<D.get(v,1e9): D[v]=d+w; P[v]=u; heapq.heappush(H,(d+w,v))
    c=[t]
    while c[-1] in P: c.append(P[c[-1]])
    print(n,'alvo',al,'eixo mais perto',t,round(math.dist(t,al)),'m; percurso',round(D.get(t,-1)),'m; reta',round(math.dist(o,t)),c[::-1][::max(1,len(c)//10)])
