import cv2, numpy as np
m=cv2.imread('/root/.claude/uploads/90e1112f-bea7-59a2-8efb-6196b16a412e/9a549e1a-image.jpg'); o=cv2.imread('orto-longe.jpg')
# parte sem letras nem carimbos a mais, à volta do terreno 2
x0,y0,x1,y1=1000,20,1386,420
def feito(i): 
    g=cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2); gx=cv2.Sobel(g,5,1,0); gy=cv2.Sobel(g,5,0,1); n=np.hypot(gx,gy); return np.minimum(n,np.percentile(n,97))
melhor=(-1,)
for s in np.arange(1.10,1.32,0.005):
    t=feito(cv2.resize(m,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR))[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]
    r=cv2.matchTemplate(feito(o),t,cv2.TM_CCOEFF_NORMED); _,v,_,l=cv2.minMaxLoc(r)
    if v>melhor[0]: melhor=(v,s,l)
print(melhor); v,s,l=melhor
W=np.float32([[1/s,0,x0-l[0]/s],[0,1/s,y0-l[1]/s]])  # orto -> mapa
tm=feito(o); g=feito(m); mk=np.zeros(tm.shape,np.uint8); mk[l[1]:l[1]+int((y1-y0)*s),l[0]:l[0]+int((x1-x0)*s)]=255; mk=np.ascontiguousarray(mk)
W=W.astype(np.float32); c,W=cv2.findTransformECC(tm,g,W,cv2.MOTION_AFFINE,(3,400,1e-7)); print('ecc',c,W)
A=cv2.invertAffineTransform(W); np.save('A.npy',A); print('mapa->orto',A)
X,Y=map(float,open('xy.txt').read().split())
def mundo(p): q=A@np.array([p[0],p[1],1.0]); return X-400+q[0]*.5, Y+300-q[1]*.5
rx=[(445,490),(785,338),(655,742),(412,830)]; vd=[(785,338),(1085,95),(1125,215),(1162,365),(845,620),(655,742)]
import json; from shapely.geometry import Polygon
P={k:[mundo((960+a/4,20+b/4)) for a,b in v] for k,v in (('roxo',rx),('verde',vd))}
for k,v in P.items(): print(k,round(Polygon(v).area),[tuple(round(c,1) for c in p) for p in v])
json.dump(P,open('limites.json','w'))
e=1760/220; i=cv2.imread('orto-perto.jpg'); f=lambda p:(int((p[0]-X+110)*e),int((Y+82.5-p[1])*e))
for k,c in (('roxo',(255,60,200)),('verde',(80,230,80))): cv2.polylines(i,[np.int32([f(p) for p in P[k]])],True,c,4)
cv2.circle(i,f((X,Y)),10,(0,0,255),-1); cv2.imwrite('encaixe.jpg',i)
