import json, urllib.request, urllib.parse, concurrent.futures as cf, ssl
B='https://sig.cm-pombal.pt/arcgis/rest/services/PDM2014/'; X,Y=-42990.4,26770.91
P=json.load(open('limites.json'))
def q(s,l,g,t,geo=False,sr=3763):
    d=dict(f='json',geometry=json.dumps(g),geometryType=t,inSR=sr,outSR=3763,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry=str(geo).lower(),where='1=1')
    r=urllib.request.Request(f'{B}{s}/MapServer/{l}/query',data=urllib.parse.urlencode(d).encode())
    return json.load(urllib.request.urlopen(r,timeout=30))
anel=[P['roxo'][0],P['verde'][0],P['verde'][1],P['verde'][2],P['verde'][3],P['verde'][4],P['roxo'][2],P['roxo'][3],P['roxo'][0]]
pol={'rings':[anel],'spatialReference':{'wkid':3763}}; cx=lambda r:({'xmin':X-r,'ymin':Y-r,'xmax':X+r,'ymax':Y+r},'esriGeometryEnvelope')
if __name__=='__main__':
    T=[('PO_ClassificacaoSolo',5),('PO_ClassificacaoSolo',8),('PO_ClassificacaoSolo',29),('PO_ClassificacaoSolo',32),('PO_ClassificacaoSolo',4),('PO_ClassificacaoSolo',11),('PO_ClassificacaoSolo',38),('PG_RAN',54),('PG_REN',57),('PG_REN',56),('PG_EstruturaEcologica',20),('PG_ZonamentoAcustico',64),('PG_ZonamentoAcustico',65),('PG_CondicionantesGerais',77),('PG_CondicionantesGerais',1),('PG_CondicionantesGerais',71),('PG_CondicionantesGerais',35),('PG_EquipamentosInfraestruturas',5),('PG_EquipamentosInfraestruturas',28),('PG_EquipamentosInfraestruturas',32),('PGRI_ARPSI',0),('PG_SistemaPatrimonial',12),('PG_PerigosidadeIncendioFlorestal',0),('PG_RecursosGeologicos',62)]
    def f(t):
        try: return t,q(*t,pol,'esriGeometryPolygon')
        except Exception as e: return t,{'error':str(e)}
    with cf.ThreadPoolExecutor(8) as ex:
        for t,r in ex.map(f,T):
            fs=r.get('features'); print(t, r.get('error') if fs is None else [{k:v for k,v in x['attributes'].items() if v not in (None,'',' ') and 'hape' not in k and k.lower() not in ('objectid','globalid')} for x in fs][:4])
