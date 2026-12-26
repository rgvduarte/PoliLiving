"""Planta de implantação do terreno 2, em folha 16:9 com o desenho PoliLiving. Corre depois de prepara.py."""
import json, math, sys, cv2, numpy as np, base64
D=json.load(open('cena.json')); W,H=1920,1080; E0,E1=-88.5,58.5; e=W/(E1-E0); N0=-9.4+H/e/2
f=lambda p:(round((p[0]-E0)*e,1),round((N0-p[1])*e,1)); pg=lambda ps,**k:'<polygon points="%s" %s/>'%(' '.join('%s,%s'%f(p) for p in ps),' '.join(f'{a.replace("_","-")}="{b}"' for a,b in k.items())); ln=lambda ps,**k:'<polyline points="%s" %s/>'%(' '.join('%s,%s'%f(p) for p in ps),' '.join(f'{a.replace("_","-")}="{b}"' for a,b in k.items()))
im=cv2.imread('tex/perto.jpg'); x0,x1=int((E0+250)*8),int((E1+250)*8); y0,y1=int((250-N0)*8),int((250-N0+H/e)*8); im=im[y0:y1,x0:x1]; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float); im=(im*.35+g[...,None]*.65); im=255-(255-np.clip(im*1.35,0,255))*.42; ok,j=cv2.imencode('.jpg',cv2.resize(im.astype('u1'),(2880,1620),interpolation=cv2.INTER_CUBIC),[1,90]); foto=base64.b64encode(j).decode()
ub,wb,c=np.array(D['ub']),np.array(D['wb']),np.array(D['centro']); L,PF=19.62,17.6; can=lambda x,a:(c+ub*x+wb*a)
o=[f'<image href="data:image/jpeg;base64,{foto}" width="{W}" height="{H}"/>']
o.append(pg(D['verde'],fill='#5f8f4e',fill_opacity=.28,stroke='#3f6d33',stroke_width=2.5))
for k,cor in(('relva','#cfe0c4'),('via','#bdbdba'),('lugares','#e4e3df'),('passeio','#f4f3ef')):
    for t in D[k]: o.append(pg(t,fill=cor,stroke=cor,stroke_width=.8))
for q in D['tras']+D['frente']: o.append(pg(q,fill='none',stroke='#6b6a66',stroke_width=1.2))
o.append(pg(D['terreno'],fill='none',stroke='#141414',stroke_width=4.5,stroke_dasharray='22 8 4 8'))
for i in(-1,0): o.append(pg([can(i*L,-PF/2),can((i+1)*L,-PF/2),can((i+1)*L,PF/2),can(i*L,PF/2)],fill='#ffffff',stroke='#141414',stroke_width=4))
for i in(-.5,.5):
    m=can(i*L,-PF/2-.3); o.append(pg([m-ub*.9-wb*1.6,m+ub*.9-wb*1.6,m],fill='#cd500e'))
def corta(l): return l
for l in D['at']: o.append(ln(l,fill='none',stroke='#cd500e',stroke_width=3.5,stroke_dasharray='26 12'))
for l in D['mt']: o.append(ln(l,fill='none',stroke='#cd500e',stroke_width=2.2,stroke_dasharray='6 9'))
def tx(p,s,t=25,peso=400,anc='middle',rot=0,cor='#141414',fundo=True):
    t=round(t*1.32)
    x,y=f(p); h=f'<text x="{x}" y="{y}" font-size="{t}" font-weight="{peso}" text-anchor="{anc}" fill="{cor}" dominant-baseline="middle"'+(f' transform="rotate({rot} {x} {y})"' if rot else '')
    return (h+' stroke="#f6f5f1" stroke-width="7" stroke-linejoin="round" paint-order="stroke">' if fundo else h+'>')+s+'</text>'
rb=-math.degrees(math.atan2(ub[1],ub[0]))
o+=[tx(can(-L/2,.4),'Bloco 1',30,600,rot=rb,fundo=False),tx(can(-L/2,4.0),'16 casas',24,400,rot=rb,fundo=False),tx(can(L/2,.4),'Bloco 2',30,600,rot=rb,fundo=False),tx(can(L/2,4.0),'16 casas',24,400,rot=rb,fundo=False)]
# cotas
def cota(a,b,s,fora):
    a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); r=-math.degrees(math.atan2(d[1],d[0])); r=(r+90)%180-90; p,q=a+fora,b+fora
    return ln([p,q],fill='none',stroke='#141414',stroke_width=1.6)+''.join(ln([z-(d+np.array([-d[1],d[0]]))*.5,z+(d+np.array([-d[1],d[0]]))*.5],fill='none',stroke='#141414',stroke_width=2.4) for z in(p,q))+tx((p+q)/2,s,22,600,rot=r)
o.append(cota(can(-L,PF/2),can(L,PF/2),'39,2 m',wb*2.2)); o.append(cota(can(L,-PF/2),can(L,PF/2),'17,6 m',ub*1.9))
o+=[tx((19.8,-4),'Zona verde cedida',26,600,cor='#2c4f23'),tx((19.8,-7.8),'3 013 m²',24,cor='#2c4f23')]
json.dump({},open('/dev/null','w'))
rua=(-50.5,-6); o.append(tx((-45.8,-2.5),'Rua Quinta dos Pereiras',22,rot=-86))
o+=[tx((-31,22),'Terreno 2',26,600),tx((-31,18.2),'2 158 m²',24),ln([(-27,16),(-20.5,8.8)],fill='none',stroke='#141414',stroke_width=1.8)]
o+=[tx((-51.4,-28),'17 lugares',24,600),tx((-51.4,-31.8),'à face da rua',22),ln([(-44.6,-27.6),(-41.0,-26.6)],fill='none',stroke='#141414',stroke_width=1.8)]
o+=[tx((19.5,-31.5),'30 lugares',24,600),tx((19.5,-35.3),'dentro do terreno',22),ln([(11.5,-31),(-.4,-27)],fill='none',stroke='#141414',stroke_width=1.8)]
o+=[tx((-20,-45.6),'Entrada de carros',22),ln([(-29.6,-45.6),(-35.8,-43.6)],fill='none',stroke='#141414',stroke_width=1.8)]
o+=[tx((21.5,-42.2),'Linha elétrica de alta tensão',22,anc='end',cor='#b4460c'),ln([(23,-42.2),(30,-42.2)],fill='none',stroke='#cd500e',stroke_width=3.5,stroke_dasharray='14 7'),tx((21.5,-46),'Linha elétrica de média tensão',22,anc='end',cor='#b4460c'),ln([(23,-46),(30,-46)],fill='none',stroke='#cd500e',stroke_width=2.2,stroke_dasharray='6 8')]
# escala e norte
x,y=f((-47.2,26.4)); s10=10*e; o.append(f'<g stroke="#141414" stroke-width="2.4" fill="none"><path d="M{x-s10} {y}h{2*s10}M{x-s10} {y-7}v14M{x} {y-7}v14M{x+s10} {y-7}v14"/></g><text x="{x+s10+12}" y="{y}" font-size="27" dominant-baseline="middle">20 m</text>')
x,y=f((-57.2,19)); o.append(f'<g fill="none" stroke="#141414" stroke-width="2.4"><path d="M{x} {y+34}V{y-30}M{x-11} {y-14}L{x} {y-32}L{x+11} {y-14}"/></g><text x="{x}" y="{y-48}" font-size="30" font-weight="600" text-anchor="middle">N</text>')
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
F=sys.argv[1]; fontes=''.join(f"@font-face{{font-family:Aileron;font-weight:{w};src:url(data:font/{x};base64,{b64(F+'/'+n)})}}" for w,n,x in json.loads(sys.argv[2]))
open('planta.html','w').write(f'<!doctype html><meta charset=utf-8><style>{fontes}*{{margin:0}}svg{{display:block;font-family:Aileron}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'+''.join(o)+'</svg>')
