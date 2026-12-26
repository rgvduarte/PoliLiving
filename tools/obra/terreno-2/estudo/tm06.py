"""PT-TM06 / ETRS89 (EPSG:3763): graus para metros."""
import math
a,f=6378137.0,1/298.257222101; e2=f*(2-f); L0=math.radians(-(8+7/60+59.19/3600)); F0=math.radians(39+40/60+5.73/3600)
def M(p): return a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*math.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*math.sin(4*p)-(35*e2**3/3072)*math.sin(6*p))
def xy(lat,lon):
    p=math.radians(lat); A=(math.radians(lon)-L0)*math.cos(p); N=a/math.sqrt(1-e2*math.sin(p)**2); T=math.tan(p)**2; C=e2/(1-e2)*math.cos(p)**2
    x=N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*e2/(1-e2))*A**5/120)
    y=M(p)-M(F0)+N*math.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*e2/(1-e2))*A**6/720)
    return x,y
if __name__=='__main__':
    x,y=xy(39.9082814,-8.6358718); print(f'{x:.2f} {y:.2f}')
