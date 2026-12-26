import json,urllib.request,concurrent.futures as cf
R='https://sig.cm-pombal.pt/arcgis/rest/services'; g=lambda u:json.load(urllib.request.urlopen(u+('&' if '?' in u else '?')+'f=json',timeout=20))
r=g(R); S=[s for s in r.get('services',[])]
def pasta(p):
    try: return g(R+'/'+p).get('services',[])
    except Exception as e: return []
with cf.ThreadPoolExecutor(8) as ex:
    for l in ex.map(pasta,r.get('folders',[])): S+=l
S=[s for s in S if s['type'] in('MapServer','FeatureServer')]; print(len(S),r.get('folders'))
def cam(s):
    try: return s['name'],s['type'],[(l['id'],l['name']) for l in g(f"{R}/{s['name']}/{s['type']}").get('layers',[])]
    except Exception as e: return s['name'],s['type'],[]
import re
with cf.ThreadPoolExecutor(8) as ex:
    for n,t,L in ex.map(cam,S):
        m=[l for l in L if re.search(r'topon|rua|arru|eixo|via|pol[ií]cia|morada|endere',l[1],re.I)]
        if m or re.search('topon|rua|via',n,re.I): print(n,t,m[:12])
