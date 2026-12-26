from consulta import *; from shapely.geometry import LineString, Polygon, shape
import concurrent.futures as cf
L={'curvas':('PG_ClassX',0)}
T={'linhas':('PG_CondicionantesGerais',77,350),'curvas':('Carta_Base',9,350),'edificios':('Carta_Base',2,350),'vias':('Carta_Base',7,350),'infra':('Carta_Base',6,200),'equip':('Carta_Base',3,900),'solo':('PO_ClassificacaoSolo',5,350),'pt':('Carta_Base',4,350),'rede':('PO_ClassificacaoSolo',39,350),'proposta':('PO_ClassificacaoSolo',25,350)}
def f(k):
    s,l,r=T[k]
    try: return k,q(s,l,*cx(r),geo=True)
    except Exception as e: return k,{'error':str(e)}
D={}
with cf.ThreadPoolExecutor(6) as ex:
    for k,r in ex.map(f,T):
        D[k]=r.get('features',[]); print(k,len(D[k]),r.get('error',''),r.get('exceededTransferLimit',''), {a:v for a,v in (D[k][0]['attributes'] if D[k] else {}).items() if v not in (None,'',' ')} )
json.dump(D,open('dados.json','w'))
t=Polygon(anel)
for l in D['linhas']:
    for p in l['geometry']['paths']:
        g=LineString([c[:2] for c in p]); print(l['attributes'].get('tipologia'), 'cruza' if g.intersects(t) else 'fora', round(g.distance(t),1), [tuple(round(v,1) for v in c) for c in g.intersection(t.buffer(30)).coords] if g.intersects(t.buffer(30)) and g.intersection(t.buffer(30)).geom_type=='LineString' else '')
