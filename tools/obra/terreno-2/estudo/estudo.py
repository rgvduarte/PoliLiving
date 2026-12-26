"""Quantos blocos cabem no terreno 2. Metros, PT-TM06, origem no pin."""
import json, math, numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely import affinity as af
from shapely.ops import unary_union
X,Y=-42990.4,26770.91; P=json.load(open('limites.json')); D=json.load(open('dados.json'))
loc=lambda ps:[(p[0]-X,p[1]-Y) for p in ps]
R=Polygon(loc(P['roxo'])); V=Polygon(loc([P['verde'][i] for i in range(6)]))
# os limites lidos na imagem dão um pouco mais do que a área oficial: encolhem-se para bater certo
k=math.sqrt(2158/R.area); print('área lida',round(R.area),round(V.area),'escala',round(k,3)); R=af.scale(R,k,k,origin=(-35.9,-23)); V2=af.scale(V,math.sqrt(3013/V.area),math.sqrt(3013/V.area),origin=(4,-5)); print(round(R.area),round(V2.area))
print('roxo',[tuple(round(v,1) for v in p) for p in R.exterior.coords[:-1]])
lin=[(l['attributes']['tipologia'],LineString([(c[0]-X,c[1]-Y) for c in p])) for l in D['linhas'] for p in l['geometry']['paths']]
L,PF=19.62,17.76
AT=[g for t,g in lin if t.startswith('Alta') and g.distance(R)<40]; MT=[g for t,g in lin if t.startswith('M') and g.distance(R)<30]
res=[]
for folga_at in (0,4,8,10,12):
    z=R.buffer(0)
    for g in AT: z=z.difference(g.buffer(folga_at)) if folga_at else z
    for rua,lado in ((5,5),(3,3)):
        a,b=R.exterior.coords[3],R.exterior.coords[0]; est=LineString([a,b]); inter=z.intersection(R.buffer(-lado).union(est.buffer(30).intersection(R.buffer(0)))) if False else z.intersection(R.buffer(-lado))
        inter=inter.difference(est.buffer(rua))
        for n in (4,3,2,1):
            best=None
            for ang in np.arange(-90,90,1.0 if n<3 else 1.5):
                blk=af.rotate(box(-n*L/2,-PF/2,n*L/2,PF/2),ang,origin=(0,0)); mb=inter.bounds
                if not mb: continue
                for x in np.arange(mb[0]+5,mb[2]-5,1.0):
                    for y in np.arange(mb[1]+5,mb[3]-5,1.0):
                        q=af.translate(blk,x,y)
                        if inter.contains(q): best=(round(ang),round(x,1),round(y,1)); break
                    if best: break
                if best: break
            if best: print(f'folga AT {folga_at} m, rua {rua}, lados {lado}: {n} blocos',best); break
        else: print(f'folga AT {folga_at} m, rua {rua}, lados {lado}: 0')
