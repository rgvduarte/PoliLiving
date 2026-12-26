from planta import *
def monta(da,d,t,passagem=4.0,corredor=5.8):
    b,ub,wb,c,atras=estudo(da,d,t); o={}
    if not R.contains(b): return None
    uR=u; wR=w; pS=np.array(s); frente=math.dist(s,n)
    ex=np.array(R.exterior.coords[2]); nx=np.array(R.exterior.coords[1]); uE=(nx-ex)/np.linalg.norm(nx-ex); wE=np.array([-uE[1],uE[0]])  # wE para poente, para dentro
    # nascente: fila encostada ao limite, com a via entre ela e o edifício
    tras=[]; livre=R.difference(b.buffer(1.2,join_style=2))
    for i in range(30):
        p=ex+uE*(1.0+2.5*i); q=Polygon([p,p+uE*2.5,p+uE*2.5+wE*5,p+wE*5]); via=Polygon([p+wE*5,p+uE*2.5+wE*5,p+uE*2.5+wE*(5+corredor),p+wE*(5+corredor)])
        if R.buffer(.15).contains(q) and via.intersection(b.buffer(1.0,join_style=2)).area<.6 and via.difference(R.buffer(.3)).area<3.0: tras.append(q)
    # poente: em frente, na faixa pública entre a rua e o terreno (perpendiculares à rua)
    fr=[]; via_sul=(0.3,0.3+passagem+.0)
    for i in range(20):
        a0=passagem+0.8+2.5*i+(2.0 if i>=8 else 0)
        if a0+2.5>frente-.2: break
        p=pS+uR*a0-wR*4.4; fr.append(Polygon([p,p+uR*2.5,p+uR*2.5+wR*5,p+wR*5]))
    # triângulo a norte, à frente do edifício: segunda fila virada para a mesma rua? só conta se couber com via
    o.update(b=b,tras=tras,frente=fr,S=b.distance(eS),N=b.distance(eN),Ru=b.distance(eR),AT=b.distance(A1),E=[Point(atras+ub*k).distance(eE) for k in (-19,19)]); return o
if __name__=='__main__':
    bst=[]
    for da in range(-18,-7,1):
        for d in np.arange(7,13,.5):
            for t in np.arange(33,42,.5):
                o=monta(da,d,t)
                if o and o['S']>=4.4 and o['N']>=.3 and o['Ru']>=4.5 and o['AT']>=8: bst.append((len(o['tras']),round(o['AT'],1),da,d,t,len(o['frente']),round(o['S'],1),round(o['N'],1),round(o['Ru'],1),[round(float(v),1) for v in o['E']]))
    bst.sort(key=lambda r:(-r[0],-r[1])); print(len(bst)); [print(x) for x in bst[:8]]
