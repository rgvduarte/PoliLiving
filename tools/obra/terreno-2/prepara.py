"""Do mapa oficial para a cena: relevo, casas vizinhas, árvores e a implantação. Metros, origem no pino, E e N."""
import json, math, numpy as np, cv2
from lugares47 import *
LUG=(-13.0,7.25,36.0); o=conta(*LUG); b,ub,wb,c,atras=estudo(*LUG); A=ang+LUG[0]
o['tras'],o['frente']=o['L']['nascente']+o['L']['norte']+o['L']['sul'],o['L']['rua']; print({k:len(v) for k,v in o['L'].items()})
# relevo: curvas de nível do mapa da Câmara, de 5 em 5 m, por placa fina
pts=[]
for l in D['curvas']:
    for r in l['geometry']['paths']:
        q=np.array(r)[:,:2]-[X,Y]; q=q[(abs(q)<340).all(1)]
        if len(q)>1:
            g=LineString(q); n_=max(2,int(g.length/22)); pts+=[(*g.interpolate(i/n_,True).coords[0],l['attributes']['elevation']) for i in range(n_+1)]
pts=np.array(pts); print('pontos',len(pts),'cotas',sorted(set(pts[:,2])))
def nucleo(d2): return np.where(d2>0,d2*np.log(np.maximum(d2,1e-9)),0)
p=pts[:,:2]/100; K_=nucleo(((p[:,None]-p[None])**2).sum(-1))+np.eye(len(p))*2e-2; Q=np.c_[np.ones(len(p)),p]; M_=np.block([[K_,Q],[Q.T,np.zeros((3,3))]]); s_=np.linalg.solve(M_,np.r_[pts[:,2],0,0,0])
def cota(e,n):
    q=np.stack([np.asarray(e,float).ravel(),np.asarray(n,float).ravel()],1)/100; return (nucleo(((q[:,None]-p[None])**2).sum(-1))@s_[:-3]+np.c_[np.ones(len(q)),q]@s_[-3:]).reshape(np.shape(e))
ee=np.arange(-300,301,6.0); E_,N_=np.meshgrid(ee,ee); Z=np.vstack([cota(E_[i:i+10],N_[i:i+10]) for i in range(0,len(ee),10)])
esc=np.array(b.exterior.coords[:-1]); print('cotas nos cantos dos blocos',cota(esc[:,0],esc[:,1]).round(1),'terreno',cota(*np.array(R.exterior.coords[:-1]).T).round(1)); base=float(cota([c[0]],[c[1]])[0])
# casas vizinhas
cs=[]
for e in D['edificios']:
    g=Polygon([(q[0]-X,q[1]-Y) for q in e['geometry']['rings'][0]]).buffer(0)
    if g.geom_type!='Polygon' or g.area<14 or 'Piscina' in e['attributes']['descr'] or g.distance(R)>300: continue
    g=g.simplify(.35); t=e['attributes']['descr']; h=3.0 if t in('Telheiro','Construções em Geral','Barraca c/rep.','Edifício em ruínas') or g.area<55 else (6.2 if g.area<420 else 8.5)
    cs.append(dict(p=[list(q) for q in g.exterior.coords[:-1]],h=h,t=t,area=g.area,z=float(cota([g.centroid.x],[g.centroid.y])[0])))
# árvores: manchas escuras e verdes da fotografia
im=cv2.imread('tex/perto.jpg'); f=cv2.GaussianBlur(im,(0,0),5).astype(float); lum=f.mean(2); vd=f[:,:,1]-f[:,:,2]*.93
esq=((lum<72)&(vd>-6)).astype(np.uint8); casa=np.zeros(esq.shape,np.uint8); px=lambda q:[int((q[0]+250)*8),int((250-q[1])*8)]
for k in cs: cv2.fillPoly(casa,[np.int32([px(q) for q in k['p']])],1)
casa=cv2.dilate(casa,np.ones((17,17))); esq[casa>0]=0; esq=cv2.morphologyEx(esq,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))); d=cv2.distanceTransform(esq,cv2.DIST_L2,5); arv=[]
dd=d.copy()
while len(arv)<900:
    _,m,_,l=cv2.minMaxLoc(dd)
    if m<8: break
    arv.append(((l[0]/8)-250,250-(l[1]/8),m/8)); cv2.circle(dd,l,int(m*1.7),0,-1)
arv=np.array(arv); print('casas',len(cs),'árvores',len(arv),'raio',arv[:,2].min().round(1),np.median(arv[:,2]).round(1),arv[:,2].max().round(1))
v=im.copy()
for x,y,r in arv: cv2.circle(v,tuple(px((x,y))),int(max(r,.8)*8),(0,255,255),3)
for k in cs: cv2.polylines(v,[np.int32([px(q) for q in k['p']])],True,(255,120,0),4)
for q in o['tras']+o['frente']: cv2.polylines(v,[np.int32([px(z) for z in q.exterior.coords])],True,(255,255,255),2)
cv2.polylines(v,[np.int32([px(z) for z in b.exterior.coords])],True,(0,0,255),5); cv2.imwrite('tex/confere.jpg',cv2.resize(v[900:3100,900:3100],(1300,1300)))
json.dump(dict(ang=A,centro=list(map(float,c)),ub=list(ub),wb=list(wb),base=base,grelha=[-300,6.0,len(ee)],Z=(Z-base).round(2).tolist(),casas=cs,arvores=arv.round(2).tolist(),terreno=list(map(list,R.exterior.coords[:-1])),verde=list(map(list,V2.exterior.coords[:-1])),blocos=[list(map(float,c+ub*L*q)) for q in(-.5,.5)],tras=[list(map(list,q.exterior.coords[:-1])) for q in o['tras']],frente=[list(map(list,q.exterior.coords[:-1])) for q in o['frente']],at=[list(map(list,g.coords)) for g in AT],mt=[list(map(list,g.coords)) for g in MT]),open('cena.json','w'))
# ---- pavimentos, relevo final e árvores que faltavam: tudo pronto a ler no motor de imagem
import shapely
from shapely.geometry import MultiPolygon
def faixa(p0,d1,d2,comp,larg): p0=np.array(p0); return Polygon([p0,p0+d1*comp,p0+d1*comp+d2*larg,p0+d2*larg])
ex=np.array(R.exterior.coords[2]); nx=np.array(R.exterior.coords[1]); uE=(nx-ex)/np.linalg.norm(nx-ex); wE=np.array([-uE[1],uE[0]]); ES=(ex-np.array(s))/np.linalg.norm(ex-np.array(s)); pS=np.array(R.exterior.coords[3])
tras=unary_union(o['tras']); frente=unary_union(o['frente'])
via=unary_union([faixa(ex+wE*5+uE*.4,uE,wE,57.5,5.65),faixa(pS-ES*6.5+w*0,ES,np.array([-ES[1],ES[0]]),math.dist(pS,ex)+5.5,5.85),faixa(ex+uE*.2,uE,wE,4,11)])
fren_faixa=frente.buffer(.6,join_style=2); terr=R.buffer(.2)
b1=b.buffer(1.5,join_style=2)
via=via.difference(b.buffer(.9,join_style=2)); via_t=via.intersection(unary_union([terr,frente.buffer(7).difference(Polygon())])); via_t=via_t.difference(frente.buffer(.02))
# passeio: à volta do edifício e entre os lugares da frente e a fachada, com o acesso à porta de cada bloco
ps=[faixa(np.array(s)+u*13.2,u,w,math.dist(s,n)-13.5,2.2)]
ent=[]
for q in (-.5,.5):
    m=c+ub*L*q-wb*PF/2; ent.append(faixa(m-ub*1.3,ub,-wb,2.6,14))
frente_zona=Polygon([np.array(s)+u*6.1,np.array(n)-u*.3,c+ub*L-wb*PF/2,c-ub*L-wb*PF/2]).buffer(.01)
pas=unary_union([b1,ps[0]]+[e_.intersection(frente_zona) for e_ in ent]).intersection(terr).difference(via_t)
lug=unary_union([tras.buffer(1.3,join_style=2).buffer(-1.3,join_style=2),frente]); rel=unary_union([terr,frente.buffer(.4)]).difference(unary_union([via_t,pas,lug]))
def tri(g):
    r=[]
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type=='Polygon' and q.area>.02: r+=[[list(z) for z in t_.exterior.coords[:3]] for t_ in shapely.constrained_delaunay_triangles(q).geoms]
    return r
# relevo em grelha apertada ao pé e larga ao longe
g=[0.0]
while g[-1]<1500: g.append(g[-1]+(1.5 if g[-1]<78 else min(60,(g[-1]-78)*.16+1.5)))
gx=np.array([-v for v in g[:0:-1]]+g); GX,GY=np.meshgrid(gx,gx); cl=lambda v:np.clip(v,-298,298); ZZ=np.vstack([cota(cl(GX[i:i+6]),cl(GY[i:i+6])) for i in range(0,len(gx),6)])-base
obra_=unary_union([terr,frente.buffer(1.0),via_t.buffer(.5)]); perto_=(abs(GX)<75)&(abs(GY)<75); dist=np.full(GX.shape,99.0); dist[perto_]=shapely.distance(shapely.points(GX[perto_],GY[perto_]),obra_); k_=np.clip(dist/9,0,1); k_=k_*k_*(3-2*k_); ZZ*=k_
from numpy import interp
def alt(x,y):
    i=np.clip(np.searchsorted(gx,x)-1,0,len(gx)-2); j=np.clip(np.searchsorted(gx,y)-1,0,len(gx)-2); a_=(x-gx[i])/(gx[i+1]-gx[i]); e_=(y-gx[j])/(gx[j+1]-gx[j]); return ZZ[j,i]*(1-a_)*(1-e_)+ZZ[j,i+1]*a_*(1-e_)+ZZ[j+1,i]*(1-a_)*e_+ZZ[j+1,i+1]*a_*e_
# árvores: outra passagem, pelas oliveiras soltas (mais escuras do que o chão à volta)
f2=cv2.GaussianBlur(im,(0,0),4).mean(2).astype(float); volta=cv2.GaussianBlur(im,(0,0),45).mean(2).astype(float); e2=((f2<volta*.74)&(f2<92)).astype(np.uint8); e2[casa>0]=0; e2=cv2.morphologyEx(e2,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
rua=np.zeros(casa.shape,np.uint8)
for l in D['vias']:
    for r in l['geometry']['paths']: cv2.polylines(rua,[np.int32([px((q[0]-X,q[1]-Y)) for q in r])],False,1,56)
e2[rua>0]=0; dd=cv2.distanceTransform(e2,cv2.DIST_L2,5); mais=[]
for x,y,r in arv: cv2.circle(dd,tuple(px((x,y))),int(r*8*1.6),0,-1)
while len(mais)<900:
    _,m,_,l=cv2.minMaxLoc(dd)
    if m<6: break
    mais.append(((l[0]/8)-250,250-(l[1]/8),m/8)); cv2.circle(dd,l,int(m*2.2),0,-1)
tod=np.vstack([arv,np.array(mais).reshape(-1,3)]); fora=shapely.distance(shapely.points(tod[:,0],tod[:,1]),obra_)>np.maximum(tod[:,2]*.6,.8); tod=tod[fora]
# e nas ruas também não
na_rua=np.array([rua[min(3999,max(0,px(q)[1])),min(3999,max(0,px(q)[0]))] for q in tod])>0; tod=tod[~(na_rua&(tod[:,2]<4))]; print('árvores ao todo',len(tod))
for k in cs: k['z']=float(min(alt(*q) for q in k['p']))
J=json.load(open('cena.json')); J.update(gx=gx.round(3).tolist(),ZZ=ZZ.round(3).tolist(),Z=None,casas=cs,arvores=[[*q,float(alt(q[0],q[1]))] for q in tod.round(2).tolist()],via=tri(via_t),passeio=tri(pas),lugares=tri(lug),relva=tri(rel),vias=[[[q[0]-X,q[1]-Y] for q in r] for l in D['vias'] for r in l['geometry']['paths'] if min(math.hypot(q[0]-X,q[1]-Y) for q in r)<140])
json.dump(J,open('cena.json','w')); print('grelha',len(gx),'triângulos',len(J['via']),len(J['passeio']),len(J['relva']),'relevo',ZZ.min().round(1),ZZ.max().round(1),'areas via',round(via_t.area),'passeio',round(pas.area),'relva',round(rel.area))
q_=np.full((1000,1000,3),60,np.uint8); f_=lambda p:(int((p[0]+50)*10),int((40-p[1])*10))
for nome,cor in(('relva',(60,120,60)),('via',(90,90,90)),('lugares',(140,140,140)),('passeio',(200,200,200))):
    for t_ in J[nome]: cv2.fillPoly(q_,[np.int32([f_(z) for z in t_])],cor)
cv2.fillPoly(q_,[np.int32([f_(z) for z in b.exterior.coords])],(255,255,255)); cv2.polylines(q_,[np.int32([f_(z) for z in R.exterior.coords])],True,(255,0,200),2)
for q in o['tras']+o['frente']: cv2.polylines(q_,[np.int32([f_(z) for z in q.exterior.coords])],True,(20,20,20),1)
cv2.imwrite('tex/pavimentos.png',q_)
