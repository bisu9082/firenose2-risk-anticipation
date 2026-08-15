#!/usr/bin/env python3
"""No-smoke ablation: R1 (35->27 feats) and R0 (7->6) without the smoke channel."""
import numpy as np, json
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import f1_score
OUT=Path("Step4"); L=301; GRID=np.linspace(0,1,L); T_STEP=1/(L-1)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
def _ttp(v): return GRID[int(np.argmax(v))] if v.max()>0 else 0.0
def _tf(v,f):
    if v.max()<=0: return 1.0
    i=np.where(v>=f*v.max())[0]; return GRID[i[0]] if i.size else 1.0
def _mr(v):
    d=np.diff(v)/T_STEP; return d.max() if d.size else 0.0
def R1(X,use_smoke=True):
    F=[]
    for s in X:
        hrr,co2,co,smk=s; row=[]
        chans=(hrr,co2,co,smk) if use_smoke else (hrr,co2,co)
        for v in chans:
            row+=[_ttp(v),_mr(v),_tf(v,0.1),_tf(v,0.5),_tf(v,0.9),v.mean(),v.std(),v.max()]
        r=co/(co2+1e-9); cr=np.where(co>co2)[0]
        row+=[GRID[cr[0]] if cr.size else 1.0,r.max(),_mr(r)]
        F.append(row)
    return np.array(F)
def R0(X,dur,use_smoke=True):
    F=[]
    for s,d in zip(X,dur):
        hrr,co2,co,smk=s; dt=d/(L-1)
        f=[hrr.max(),co2.max(),np.trapz(co,dx=dt),np.trapz(co2,dx=dt),co.max()/(co2.max()+1e-9),co.max()]
        if use_smoke: f.append(smk.max())
        F.append(f)
    return np.array(F)
def cv(M):
    per=[]
    for seed in range(5):
        for tr,te in StratifiedKFold(4,shuffle=True,random_state=seed).split(M,y):
            sc=StandardScaler().fit(M[tr])
            m=RandomForestClassifier(200,class_weight="balanced",random_state=seed,n_jobs=-1)
            m.fit(sc.transform(M[tr]),y[tr])
            per.append(f1_score(y[te],m.predict(sc.transform(M[te])),average="macro"))
    return float(np.mean(per)),float(np.std(per))
res={}
for name,M in (("R1_with_smoke",R1(X,True)),("R1_no_smoke",R1(X,False)),
               ("R0_with_smoke",R0(X,dur,True)),("R0_no_smoke",R0(X,dur,False))):
    mu,sd=cv(M); res[name]={"f1_mean":round(mu,4),"f1_std":round(sd,4)}
(OUT/"smoke_ablation.json").write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
