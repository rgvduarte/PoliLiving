import json,urllib.request,urllib.parse
R='https://sig.cm-pombal.pt/arcgis/rest/services/Toponimia_2024/MapServer/0'; X,Y=-42990.4,26770.91
g=lambda u,d=None:json.load(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode(d).encode() if d else None),timeout=25))
m=g(R+'?f=json'); C=[(f['name'],f.get('alias'),f['type']) for f in m.get('fields',[])]; print(m.get('error') or C)
import re
N=[c[0] for c in C if re.search(r'rua|topon|arru|via|design|lugar|freg|local',c[0]+' '+(c[1] or ''),re.I)]; print('campos',N)
for r in (90,200):
    d=dict(f='json',geometry=json.dumps(dict(xmin=X-r,ymin=Y-r,xmax=X+r,ymax=Y+r)),geometryType='esriGeometryEnvelope',inSR=3763,outSR=3763,spatialRel='esriSpatialRelIntersects',outFields=','.join(N) or '*',returnGeometry='true')
    q=g(R+'/query',d); fs=q.get('features',[]); print(r,q.get('error'),len(fs))
    T={}
    for f in fs:
        k=tuple(str(f['attributes'].get(n)) for n in N); p=f['geometry']; D=((p['x']-X)**2+(p['y']-Y)**2)**.5; e=T.get(k,(0,1e9)); T[k]=(e[0]+1,min(e[1],D))
    for k,v in sorted(T.items(),key=lambda t:t[1][1])[:14]: print(v[0],round(v[1]),k)
