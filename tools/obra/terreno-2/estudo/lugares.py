exec(open('implanta.py').read().split("for N in (1,2,3):")[0])
import itertools
from shapely.prepared import prep
eS=LineString([R.exterior.coords[3],R.exterior.coords[2]]); eN=LineString([R.exterior.coords[0],R.exterior.coords[1]]); eR=LineString([s,n]); eE=LineString([R.exterior.coords[1],R.exterior.coords[2]])
A1=min(AT,key=lambda g:g.distance(eE))
def melhor(N,at,cond):
    out=[]
    for da in range(-16,13,2):
        a=ang+da
        for d in np.arange(6,16,1.0):
            for t in np.arange(15,48,.75):
                b=bloco(t,d,N,a)
                if not R.contains(b): continue
                S,Nn,Ru,E=b.distance(eS),b.distance(eN),b.distance(eR),b.distance(A1)
                if E<at or Ru<6: continue
                v=cond(S,Nn,Ru,E)
                if v is not None: out.append((round(v,2),da,d,t,round(S,1),round(Nn,1),round(Ru,1),round(E,1)))
    return max(out,default=None)
print('2 blocos, passagem a sul',melhor(2,8,lambda S,N_,Ru,E:S if N_>=.3 else None)); print('2 blocos, passagem a norte',melhor(2,8,lambda S,N_,Ru,E:N_ if S>=.3 else None)); print('2 blocos, folgas iguais',melhor(2,8,lambda S,N_,Ru,E:min(S,N_)+.02*Ru))
