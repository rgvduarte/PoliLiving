from parque import *
ex=np.array(R.exterior.coords[2]); nx=np.array(R.exterior.coords[1]); uE=(nx-ex)/np.linalg.norm(nx-ex); wE=np.array([-uE[1],uE[0]]); pS=np.array(R.exterior.coords[3]); eS_=(ex-pS)/np.linalg.norm(ex-pS); nS=np.array([-eS_[1],eS_[0]])
def ret(p,a,b,la,lb): p=np.array(p); return Polygon([p,p+a*la,p+a*la+b*lb,p+b*lb])
def conta(da,d,t,corr=5.6):
    b,ub,wb,c,atras=estudo(da,d,t)
    if not R.contains(b): return None
    S,N_,Ru,AT_=b.distance(eS),b.distance(eN),b.distance(eR),b.distance(A1)
    if AT_<12.5 or Ru<3 or N_<.3 or S<3.6: return None
    fora=b.buffer(1.2,join_style=2); terr=R.buffer(.15); L_={'nascente':[],'norte':[],'sul':[],'rua':[]}
    # fila a nascente, com a via ao lado
    for i in range(30):
        q=ret(ex+uE*(.6+2.5*i),uE,wE,2.5,5); v=ret(ex+uE*(.6+2.5*i)+wE*5,uE,wE,2.5,corr)
        if terr.contains(q) and v.intersection(b.buffer(.9,join_style=2)).area<.5 and v.difference(R.buffer(.4)).area<3.2: L_['nascente'].append(q)
    # do outro lado da mesma via, a norte do edifício
    for i in range(30):
        q=ret(ex+uE*(1.4+2.5*i)+wE*(5+corr),uE,wE,2.5,5)
        if terr.contains(q) and not q.intersects(fora): L_['norte'].append(q)
    # do lado norte da entrada, a sul do edifício
    for i in range(12):
        q=ret(pS+eS_*(3.2+2.5*i)+nS*(.2+corr),eS_,nS,2.5,5)
        if terr.contains(q) and not q.intersects(fora): L_['sul'].append(q)
    fr=math.dist(s,n); k=int((fr-corr-.6)//2.5)
    for i in range(k): L_['rua'].append(ret(pS+u*(corr+.5+2.5*i)-w*4.6,u,w,2.5,5))
    return dict(b=b,L=L_,S=S,N=N_,Ru=Ru,AT=AT_,n=sum(map(len,L_.values())))
if __name__=='__main__':
    r=[]
    for da in np.arange(-13,-9.4,.5):
        for d in np.arange(6.75,9,.25):
            for t in np.arange(34.5,38.5,.25):
                o=conta(da,d,t)
                if o: r.append((o['n'],round(o['N'],1),float(da),float(d),float(t),{k:len(v) for k,v in o['L'].items()},round(o['S'],1),round(o['Ru'],1),round(o['AT'],1)))
    r.sort(key=lambda x:(-x[0],-x[1])); print(len(r)); [print(x) for x in r[:6]]
