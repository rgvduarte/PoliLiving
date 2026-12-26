"""Edifícios e curvas de nível da vila, do mapa público da Câmara, por quadrículas."""
from consulta import *; import math, concurrent.futures as cf
P_=250; T=[]
for i in range(-6,7):
    for j in range(-4,7):
        x,y=(i+.5)*P_,(j+.5)*P_; r=math.hypot(x,y); a=math.degrees(math.atan2(x,y))%360
        if r<1650 and (15<a<125 or r<500): T.append((i,j))
def f(t):
    i,j=t; g={'xmin':X+i*P_,'ymin':Y+j*P_,'xmax':X+(i+1)*P_,'ymax':Y+(j+1)*P_}; o=[]
    for l in (2,9):
        for v in range(3):
            try: o.append(q('Carta_Base',l,g,'esriGeometryEnvelope',geo=True)); break
            except Exception as e: err=e
        else: o.append({'features':[],'erro':str(err)})
    return t,o
E,C,falhas,cheias={},{},0,0
with cf.ThreadPoolExecutor(6) as ex:
    for t,(e,c) in ex.map(f,T):
        falhas+=('erro' in e)+('erro' in c); cheias+=bool(e.get('exceededTransferLimit'))
        for k in e.get('features',[]): E[k['attributes']['objectid']]=dict(p=[[round(a-b,2) for a,b in zip(q_[:2],(X,Y))] for q_ in k['geometry']['rings'][0]],t=k['attributes']['descr'])
        for k in c.get('features',[]): C[k['attributes']['objectid']]=dict(z=k['attributes']['elevation'],p=[[[round(q_[0]-X,1),round(q_[1]-Y,1)] for q_ in r] for r in k['geometry']['paths']])
print(len(T),'quadrículas; edifícios',len(E),'curvas',len(C),'falhas',falhas,'cheias',cheias,sorted({c['z'] for c in C.values()})[-3:])
json.dump(dict(E=list(E.values()),C=list(C.values())),open('longe.json','w'))
