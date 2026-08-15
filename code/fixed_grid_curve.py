#!/usr/bin/env python3
"""Coverage-lead tradeoff: sweep confidence threshold per representation (fixed 60 s grid).
If the dynamic curve dominates at matched coverage, H2 survives in coverage-matched form."""
import numpy as np, json
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
OUT=Path(__file__).resolve().parent
L=301; GRID=np.linspace(0,1,L)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
def fed_time(s,d):
    co=s[2]; f=np.cumsum(co*1e6/35000.0)*((d/(L-1))/60.0)
    i=np.where(f>=1.0)[0]; return GRID[i[0]]*d if i.size else d
haz=np.array([fed_time(X[i],dur[i]) for i in range(len(y))])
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
def probs(ff):
    TG=np.arange(60,3601,60.); P=[None]*len(y)
    for tr,te in StratifiedKFold(4,shuffle=True,random_state=0).split(X,y):
        F=np.array([ff(X[i],L-1,dur[i]) for i in tr]); sc=StandardScaler().fit(F)
        m=RandomForestClassifier(200,class_weight="balanced",random_state=0,n_jobs=-1).fit(sc.transform(F),y[tr])
        for i in te:
            tg=TG[TG<=dur[i]]
            P[i]=(m.predict_proba(sc.transform(np.array([ff(X[i],idx_at(t,dur[i]),dur[i]) for t in tg]))),tg) if tg.size else (np.zeros((0,4)),tg)
    return P
Pd=probs(f_dyn); Ps=probs(f_sta)
def curve(P,K=3):
    rows=[]
    for th in np.arange(0.30,0.81,0.05):
        tc=np.full(len(y),np.nan); wrong=0; call=0
        for i in range(len(y)):
            pp,tg=P[i]
            if pp.shape[0]==0: continue
            conf=pp.max(1); pred=pp.argmax(1)
            ok=conf>=th
            for a in range(len(ok)-K+1):
                if ok[a:a+K].all():
                    call+=1; tc[i]=tg[a]
                    if not (pred[a:a+K]==y[i]).all(): wrong+=1; tc[i]=np.nan  # false call -> no correct lead
                    break
        c=~np.isnan(tc); ld=np.where(c,np.maximum(haz-tc,0),0)
        rows.append({"theta":round(float(th),2),
                     "call_rate_any":round(call/len(y),3),
                     "correct_call_rate":round(float(c.mean()),3),
                     "false_call_rate":round(wrong/len(y),3),
                     "mean_lead":round(float(ld.mean()),0),
                     "median_lead_called":round(float(np.nanmedian((haz-tc)[c])),0) if c.any() else None})
    return rows
res={"dynamic":curve(Pd),"static":curve(Ps)}
(OUT/"fixed_grid_curve.json").write_text(json.dumps(res,indent=2))
for k in res:
    print(k)
    for r in res[k]: print(" ",r)
