import json,urllib.request,urllib.parse,collections
R='https://sig.cm-pombal.pt/arcgis/rest/services/Toponimia_2024/MapServer/0'; X,Y=-42990.4,26770.91
d=dict(f='json',where="UPPER(toponimo) LIKE '%PEREIR%' OR UPPER(toponimo) LIKE '%CASINHA%'",outFields='toponimo,freguesia',outSR=3763,returnGeometry='true')
fs=json.load(urllib.request.urlopen(R+'/query',data=urllib.parse.urlencode(d).encode(),timeout=25))['features']
T=collections.defaultdict(list)
for f in fs:
    p=f['geometry']; T[(f['attributes']['toponimo'],f['attributes']['freguesia'])].append((round(p['x']-X),round(p['y']-Y)))
for k,v in sorted(T.items(),key=lambda t:min(abs(a)+abs(b) for a,b in t[1])): print(len(v),k,sorted(v,key=lambda p:abs(p[0])+abs(p[1]))[:8])
