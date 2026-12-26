"""Junta a vila ao fundo a cena.json: relevo pelas curvas de nível e edifícios, no cone para onde a câmara olha."""
import json, numpy as np, math, cv2
from shapely.geometry import Polygon
D=json.load(open('cena.json')); F=json.load(open('longe.json')); g=np.array(D['gx']); base=D['base']
if 'ZZ0' not in D: D['ZZ0']=D['ZZ']
Z=np.array(D['ZZ0'])
# relevo largo: mapa de 20 m, preenchido pelas curvas e alisado por difusão
n=170; lado=20.0; ij=lambda p:(p/lado+n/2)
soma=np.zeros((n,n)); peso=np.zeros((n,n))
for c in F['C']:
    for r in c['p']:
        r=np.array(r)
        for a,b in zip(r[:-1],r[1:]):
            m=max(1,int(np.hypot(*(b-a))/8))
            for t in np.linspace(0,1,m,endpoint=False):
                x,y=ij(a+(b-a)*t).astype(int)
                if 0<=x<n and 0<=y<n: soma[y,x]+=c['z']; peso[y,x]+=1
fixo=peso>0; H=np.where(fixo,soma/np.maximum(peso,1),0)
# por níveis: preenche do grosso para o fino
def enche(H,f):
    if min(H.shape)<=6: v=H[f].mean() if f.any() else 80.0; return np.where(f,H,v)
    a,b=H.shape; a2,b2=(a+1)//2,(b+1)//2; s=np.zeros((a2,b2)); w=np.zeros((a2,b2)); yy,xx=np.nonzero(f); np.add.at(s,(yy//2,xx//2),H[yy,xx]); np.add.at(w,(yy//2,xx//2),1)
    U=enche(np.where(w>0,s/np.maximum(w,1),0),w>0); U=cv2.resize(U,(b,a),interpolation=cv2.INTER_LINEAR); r=np.where(f,H,U)
    for _ in range(60):
        k=cv2.blur(r,(3,3)); r=np.where(f,H,k)
    return r
W=cv2.GaussianBlur(enche(H,fixo),(0,0),1.6)-base
XX,YY=np.meshgrid(g,g); mapa=cv2.remap(W.astype('f4'),ij(XX).astype('f4')-.5,ij(YY).astype('f4')-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
r=np.maximum(abs(XX),abs(YY)); k=np.clip((r-170)/110,0,1); k=k*k*(3-2*k); Z=Z*(1-k)+mapa*k
def alt(x,y):
    i=int(np.clip(np.searchsorted(g,x)-1,0,len(g)-2)); j=int(np.clip(np.searchsorted(g,y)-1,0,len(g)-2)); a=np.clip((x-g[i])/(g[i+1]-g[i]),0,1); e=np.clip((y-g[j])/(g[j+1]-g[j]),0,1); return float(Z[j,i]*(1-a)*(1-e)+Z[j,i+1]*a*(1-e)+Z[j+1,i]*(1-a)*e+Z[j+1,i+1]*a*e)
L=[]; rng=np.random.default_rng(2)
for e in F['E']:
    p=Polygon(e['p']).buffer(0)
    if p.geom_type!='Polygon' or p.area<40: continue
    c=p.centroid
    if math.hypot(c.x,c.y)<300: continue
    p=p.simplify(.8); q=[list(map(float,v)) for v in p.exterior.coords[:-1]]
    h=3.4 if e['t'] in('Construções em Geral','Telheiro') and p.area<120 else (6.5 if p.area<200 else (9.5 if p.area<600 else (13.0 if p.area<2500 else 9.0))); h+=float(rng.choice([0,0,3.0])) if p.area>200 else 0
    L.append(dict(p=q,h=h,z=min(alt(*v) for v in q)))
for k_ in D['casas']: k_['z']=min(alt(*q) for q in k_['p'])
for a in D['arvores']: a[3]=alt(a[0],a[1])
D['ZZ']=Z.round(3).tolist(); D['longe']=L; json.dump(D,open('cena.json','w')); print('edifícios ao longe',len(L),'relevo',Z.min().round(1),Z.max().round(1),'perto',Z[abs(g)<60][:,abs(g)<60].min().round(1),Z[abs(g)<60][:,abs(g)<60].max().round(1))
