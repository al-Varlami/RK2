import math
from generate import ROOT

def write(name,v,f):
    with (ROOT/'assets'/name).open('w') as out:
        for p in v: out.write('v %.5f %.5f %.5f\n'%tuple(p))
        for face in f: out.write('f '+' '.join(str(i+1) for i in face)+'\n')

def build():
    v=[]; f=[]; n=33
    for j in range(n):
        for i in range(n):
            x=(i-16)*1.25; z=(j-16)*1.25
            r=math.hypot(x-5,z+4)
            y=.32*math.sin(x*.65)*math.cos(z*.5)+.22*math.sin(z*.9+x*.4)-.85*math.exp(-(r/2.5)**2)+.55*math.exp(-((r-3)/.7)**2)
            v.append((x,y,z))
    for j in range(n-1):
        for i in range(n-1):
            a=j*n+i; f.extend([(a,a+n,a+1),(a+1,a+n,a+n+1)])
    write('mars.obj',v,f)
if __name__=='__main__': build()
