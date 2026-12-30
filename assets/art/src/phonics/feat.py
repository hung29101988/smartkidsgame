"""feature track every 10 ms: level dB, voicing 0-9, spectral centroid (kHz), low band share"""
import wave, array, math, cmath
def rd(f):
    w=wave.open(f); a=array.array("h",w.readframes(w.getnframes())); return [x/32768 for x in a], w.getframerate()
def fft(x):
    n=len(x)
    if n==1: return x
    e,o=fft(x[::2]),fft(x[1::2]); r=[0]*n
    for k in range(n//2):
        t=cmath.exp(-2j*math.pi*k/n)*o[k]; r[k]=e[k]+t; r[k+n//2]=e[k]-t
    return r
def track(x,sr,a,b,hop=.01,win=512):
    out=[]; t=a
    while t<b:
        i=int(t*sr); s=x[max(0,i-win//2):i+win//2]; s+= [0]*(win-len(s)); e=math.sqrt(sum(v*v for v in s)/win)+1e-6
        X=fft([v*(.5-.5*math.cos(2*math.pi*k/win)) for k,v in enumerate(s)])[:win//2]; P=[abs(c)**2 for c in X]; T=sum(P)+1e-12
        cen=sum(k*p for k,p in enumerate(P))*sr/win/T; hi=sum(p for k,p in enumerate(P) if k*sr/win>3000)/T
        L=x[max(0,i-480):i+480]; L+=[0]*(960-len(L)); best=0; e0=sum(v*v for v in L[:600])+1e-9
        for lag in range(80,340,4):
            c=sum(L[j]*L[j+lag] for j in range(0,600,2))*2; e1=sum(v*v for v in L[lag:lag+600])+1e-9; best=max(best,c/math.sqrt(e0*e1))
        out.append((t,20*math.log10(e),best,cen/1000,hi)); t+=hop
    return out
if __name__=="__main__":
    import sys
    f,segs=sys.argv[1],sys.argv[2:]; x,sr=rd(f)
    for s in segs:
        n,a,b=s.split(":"); T=track(x,sr,float(a),float(b),.015); print(n,a,b); print(" dB",*[f"{-round(q[1]):2d}" for q in T]); print(" vo",*[f"{max(0,int(q[2]*9.9)):2d}" for q in T]); print(" kH",*[f"{min(99,round(q[3]*10)):2d}" for q in T])
