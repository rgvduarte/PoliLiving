import numpy as np, math
exec(open('estudo.py').read().split("res=[]")[0])
s,n=R.exterior.coords[3],R.exterior.coords[0]; ang=math.degrees(math.atan2(n[1]-s[1],n[0]-s[0])); u=np.array([math.cos(math.radians(ang)),math.sin(math.radians(ang))]); w=np.array([u[1],-u[0]])   # u: ao longo da rua para norte; w: para dentro
print('rua: ângulo',round(ang,1),'frente',round(math.dist(s,n),1))
def bloco(t,d,n,ang=ang):
    c=np.array(s)+u*t+w*(d+PF/2); return af.translate(af.rotate(box(-n*L/2,-PF/2,n*L/2,PF/2),ang,origin=(0,0)),*c)
for N in (1,2,3):
    for d in np.arange(0,30,1):
        m=max(((min(R.exterior.distance(Point(p)) for p in list(b.exterior.coords)[:-1]),t) for t in np.arange(0,60,.25) for b in [bloco(t,d,N)] if R.contains(b)),default=None)
        if m: b=bloco(m[1],d,N); print(N,'recuo da rua',d,'folga mínima aos limites',round(m[0],1),'t',m[1],'AT',[round(b.distance(g),1) for g in AT],'MT',[round(b.distance(g),1) for g in MT])
