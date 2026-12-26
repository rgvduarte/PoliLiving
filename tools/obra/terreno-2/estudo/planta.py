exec(open('lugares.py').read().split("print('2 blocos, passagem")[0])
from PIL import Image, ImageDraw
def lugares_ao_longo(origem, dirc, fora, n, zona, w=2.5, c=5.0):
    """lugares perpendiculares a uma via: começa em origem, anda em dirc, fundo para 'fora'"""
    r=[]
    for i in range(n):
        p=np.array(origem)+np.array(dirc)*w*i; q=Polygon([p,p+np.array(dirc)*w,p+np.array(dirc)*w+np.array(fora)*c,p+np.array(fora)*c])
        if zona.buffer(.05).contains(q): r.append(q)
    return r
def estudo(da,d,t,N=2):
    b=bloco(t,d,N,ang+da); a=math.radians(ang+da); ub=np.array([math.cos(a),math.sin(a)]); wb=np.array([ub[1],-ub[0]]); c=np.array(b.centroid.coords[0])
    atras=c+wb*(PF/2); return b,ub,wb,c,atras
if __name__=='__main__':
    r=melhor(2,8,lambda S,N_,Ru,E:S if N_>=.5 else None); print(r); b,ub,wb,c,atras=estudo(r[1],r[2],r[3])
    print('atrás até ao limite nascente',[round(Point(atras+ub*k).distance(eE),1) for k in (-19,0,19)],'à frente até à rua',[round(Point(c-wb*PF/2+ub*k).distance(eR),1) for k in (-19,0,19)])
    e=1760/220; im=Image.open('orto-perto.jpg').convert('RGB'); g=ImageDraw.Draw(im,'RGBA'); f=lambda p:((p[0]+110)*e,(82.5-p[1])*e); pg=lambda q,cor,l=None,w=3: (g.polygon([f(p) for p in q.exterior.coords],fill=cor), l and g.line([f(p) for p in q.exterior.coords],fill=l,width=w))
    pg(V2,(80,190,90,60),(90,220,100,255)); pg(R,(255,255,255,40),(200,80,255,255),4)
    for k in range(2): pg(bloco(r[3]+(k-.5)*0,r[2],1,ang) if False else af.translate(af.rotate(box(-L/2,-PF/2,L/2,PF/2),ang+r[1],origin=(0,0)),*(c+ub*L*(k-.5))),(255,255,255,220),(20,20,20,255))
    for x in AT: g.line([f(p) for p in x.coords],fill=(255,60,40,255),width=4)
    for x in MT: g.line([f(p) for p in x.coords],fill=(255,190,40,255),width=4)
    im.crop((380,180,1560,1180)).save('planta.png')
