import numpy as np
from pathlib import Path
OUT=Path(__file__).resolve().parent
L=301; GRID=np.linspace(0,1,L)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
TG=np.arange(60,3601,60.)
def idx_at(t,d): return min(int(t/d*(L-1)),L-1)
def f_dyn(s,ix,d):
    ts=GRID[:ix+1]*d; row=[]
    for v in s[:,:ix+1]:
        tp=ts[int(np.argmax(v))] if v.max()>0 else 0.0
        dv=np.diff(v); dt=np.diff(ts); rise=(dv/np.maximum(dt,1e-9)).max() if dv.size else 0.0
        row+=[tp,rise,v.mean(),v.std(),v.max()]
    return row
def f_sta(s,ix,d):
    dt=d/(L-1); hrr,co2,co,smk=s[:,:ix+1]
    return [hrr.max(),co2.max(),np.trapz(co,dx=dt),np.trapz(co2,dx=dt),
            co.max()/(co2.max()+1e-9),co.max(),smk.max()]
n=len(y); ngmax=len(TG)
Bd=np.zeros((n,ngmax,20)); Bs=np.zeros((n,ngmax,7)); nw=np.zeros(n,int)
Fd=np.zeros((n,20)); Fs=np.zeros((n,7))
for i in range(n):
    tg=TG[TG<=dur[i]]; nw[i]=len(tg)
    for j,t in enumerate(tg):
        ix=idx_at(t,dur[i])
        Bd[i,j]=f_dyn(X[i],ix,dur[i]); Bs[i,j]=f_sta(X[i],ix,dur[i])
    Fd[i]=f_dyn(X[i],L-1,dur[i]); Fs[i]=f_sta(X[i],L-1,dur[i])
np.savez(OUT/"fg_feats.npz",Bd=Bd,Bs=Bs,nw=nw,Fd=Fd,Fs=Fs,TG=TG)
print("cached",Bd.shape,Bs.shape,nw.sum())
