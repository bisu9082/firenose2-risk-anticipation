#!/usr/bin/env python3
"""Fixed-grid arrays for Fig4(new)/Fig5(regen). Seed 0, cached features."""
import numpy as np, json
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
OUT=Path(__file__).resolve().parent
L=301; GRID=np.linspace(0,1,L)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
z=np.load(OUT/"fg_feats.npz"); Bd,Bs,nw,Fd,Fs,TG=z["Bd"],z["Bs"],z["nw"],z["Fd"],z["Fs"],z["TG"]
def fed_series(s,d):
    co=s[2]; return np.cumsum(co*1e6/35000.0)*((d/(L-1))/60.0)
def fed_time(s,d):
    f=fed_series(s,d); i=np.where(f>=1.0)[0]; return GRID[i[0]]*d if i.size else d
haz=np.array([fed_time(X[i],dur[i]) for i in range(len(y))])
def run(B,F):
    P=np.zeros((len(y),len(TG),4))
    for tr,te in StratifiedKFold(4,shuffle=True,random_state=0).split(F,y):
        sc=StandardScaler().fit(F[tr])
        m=RandomForestClassifier(200,class_weight="balanced",random_state=0,n_jobs=-1).fit(sc.transform(F[tr]),y[tr])
        for i in te:
            if nw[i]: P[i,:nw[i]]=m.predict_proba(sc.transform(B[i,:nw[i]]))
    return P
Pd=run(Bd,Fd); Ps=run(Bs,Fs)
K=3; TH=0.6
# speciation call (dyn)
t_call=np.full(len(y),np.nan)
for i in range(len(y)):
    pp=Pd[i,:nw[i]]
    if not len(pp): continue
    ok=(pp.argmax(1)==y[i])&(pp.max(1)>=TH)
    for a in range(len(ok)-K+1):
        if ok[a:a+K].all(): t_call[i]=TG[a]; break
# window accuracy vs time
acc_d=np.full(len(TG),np.nan); acc_s=np.full(len(TG),np.nan)
for j in range(len(TG)):
    m=nw>j
    if m.sum()>=10:
        acc_d[j]=float((Pd[m,j].argmax(1)==y[m]).mean())
        acc_s[j]=float((Ps[m,j].argmax(1)==y[m]).mean())
# hazard weights + coverage-matched alerts (dyn pipeline)
fedT0=np.array([np.interp(300.0,GRID*dur[i],fed_series(X[i],dur[i])) for i in range(len(y))])
w=np.array([np.median(fedT0[y==k]) for k in range(4)]); wn=w/w.max()
def alerts(score,thr):
    ld=np.full(len(y),np.nan)
    for i in range(len(y)):
        s=score[i,:nw[i]]
        if not len(s): continue
        ok=s>=thr
        for a in range(len(ok)-K+1):
            if ok[a:a+K].all(): ld[i]=haz[i]-TG[a]; break
    return ld
lead_plain=alerts(Pd.max(2),0.6); lead_hz=alerts(np.einsum("itc,c->it",Pd,wn),0.79)
np.savez(OUT/"fg_fig_arrays.npz",Pd=Pd,Ps=Ps,TG=TG,nw=nw,haz=haz,t_call=t_call,
         acc_d=acc_d,acc_s=acc_s,w=w,dur=dur,y=y,lead_plain=lead_plain,lead_hz=lead_hz)
print("rates: call %.3f before %.3f margin %.0f | plain %.3f/%.0f hz %.3f/%.0f"%(
 (~np.isnan(t_call)).mean(),((~np.isnan(t_call))&(t_call<haz)).mean(),
 np.median((haz-t_call)[(~np.isnan(t_call))&(t_call<haz)]),
 np.isfinite(lead_plain).mean(),np.nanmedian(lead_plain),
 np.isfinite(lead_hz).mean(),np.nanmedian(lead_hz)))
