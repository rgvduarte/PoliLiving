import json,urllib.request,urllib.parse,math
R='https://sig.cm-pombal.pt/arcgis/rest/services/Toponimia_2024/MapServer/0'; X,Y=-42990.4,26770.91
d=dict(f='json',geometry=json.dumps(dict(xmin=X-450,ymin=Y-450,xmax=X+450,ymax=Y+450)),geometryType='esriGeometryEnvelope',inSR=3763,outSR=3763,spatialRel='esriSpatialRelIntersects',outFields='toponimo',returnGeometry='true')
fs=json.load(urllib.request.urlopen(R+'/query',data=urllib.parse.urlencode(d).encode(),timeout=25))['features']
P=json.load(open('limites.json'))['roxo']; print('lote',[(round(a-X),round(b-Y)) for a,b in P])
T={}
for f in fs:
    k=(f['attributes']['toponimo'] or '').strip()
    if len(k)>5: T.setdefault(k,[]).append((round(f['geometry']['x']-X),round(f['geometry']['y']-Y)))
for k,v in sorted(T.items(),key=lambda t:min(math.hypot(*p) for p in t[1]))[:22]: print(round(min(math.hypot(*p) for p in v)),k,sorted(v,key=lambda p:math.hypot(*p))[:7])
V=json.load(open('dados.json'))['vias']
def ds(p,a,b):
    t=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/(((b[0]-a[0])**2+(b[1]-a[1])**2) or 1))); return math.hypot(p[0]-a[0]-t*(b[0]-a[0]),p[1]-a[1]-t*(b[1]-a[1]))
C=(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)); L=[]
for v in V:
    for c in v['geometry']['paths']: L.append((min(ds(C,a,b) for a,b in zip(c,c[1:])),v['attributes'].get('layer'),[(round(a-X),round(b-Y)) for a,b in c][::max(1,len(c)//9)]))
print('eixos'); [print(round(l[0]),l[1],l[2]) for l in sorted(L,key=lambda l:l[0])[:5]]
