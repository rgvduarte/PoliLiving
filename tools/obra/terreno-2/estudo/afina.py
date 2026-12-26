from parque import *
bst=[]
for da in np.arange(-12.5,-9,.5):
    for d in np.arange(7,9.6,.25):
        for t in np.arange(35,39,.25):
            o=monta(da,d,t)
            if o and o['S']>=4 and o['N']>=.3 and o['Ru']>=3.5 and o['AT']>=12.5: bst.append((len(o['tras']),round(o['N'],2),float(da),float(d),float(t),len(o['frente']),round(o['S'],1),round(o['Ru'],1),round(o['AT'],1),[round(float(v),1) for v in o['E']]))
bst.sort(key=lambda r:(-r[0],-r[1])); print(len(bst)); [print(x) for x in bst[:6]]
