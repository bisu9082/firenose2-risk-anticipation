#!/usr/bin/env python3
"""5-seed coverage-matched H2 on fixed 60 s grid (features cached)."""
import numpy as np, json
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from scipy import stats
OUT=Path(__file__).resolve().parent
L=301; GRID=np.linspace(0,1,L)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
z=np.load(OUT/"fg_feats.npz"); Bd,Bs,nw,Fd,Fs,TG=z["Bd"],z["Bs"],z["nw"],z["Fd"],z["Fs"],z["TG"]
def fed_time(s,d):
    co=s[2]; f=np.cumsum(co*1e6/35000.0)*((d/(L-1))/60.0)
    i=np.where(f>=1.0)[0]; return GRID[i[0]]*d if i.size else d
haz=np.array([fed_time(X[i],dur[i]) for i in range(len(y))])
K=3; SEEDS=range(5); THS=np.arange(0.30,0.86,0.05)
def run(B,F,seed):
    P=[None]*len(y)
    for tr,te in StratifiedKFold(4,shuffle=True,random_state=seed).split(F,y):
        sc=StandardScaler().fit(F[tr])
        m=RandomForestClassifier(200,class_weight="balanced",random_state=seed,n_jobs=-1).fit(sc.transform(F[tr]),y[tr])
        for i in te:
            P[i]=m.predict_proba(sc.transform(B[i,:nw[i]])) if nw[i] else np.zeros((0,4))
    return P
def eval_th(P,th):
    tc=np.full(len(y),np.nan); anyc=0
    for i in range(len(y)):
        pp=P[i]
        if pp.shape[0]==0: continue
        ok=pp.max(1)>=th; pred=pp.argmax(1)
        for a in range(len(ok)-K+1):
            if ok[a:a+K].all():
                anyc+=1
                if (pred[a:a+K]==y[i]).all(): tc[i]=TG[a]
                break
    c=~np.isnan(tc); ld=np.where(c,np.maximum(haz-tc,0),0)
    return anyc/len(y), ld, float(c.mean())
lead_d=np.zeros((5,len(y))); lead_s=np.zeros((5,len(y))); rows=[]
for s in SEEDS:
    Pd=run(Bd,Fd,s); Ps=run(Bs,Fs,s)
    # match static coverage to dynamic theta=0.6 operating point
    cov_d,ld,cr_d=eval_th(Pd,0.6)
    best=None
    for th in THS:
        cov,ls,cr_s=eval_th(Ps,th)
        if best is None or abs(cov-cov_d)<best[0]: best=(abs(cov-cov_d),th,cov,ls,cr_s)
    _,th_s,cov_s,ls,cr_s=best
    lead_d[s]=ld; lead_s[s]=ls
    rows.append({"seed":s,"cov_dyn":round(cov_d,3),"cov_sta":round(cov_s,3),"theta_sta":round(float(th_s),2),
                 "mean_lead_dyn":round(float(ld.mean()),1),"mean_lead_sta":round(float(ls.mean()),1),
                 "correct_rate_dyn":round(cr_d,3),"correct_rate_sta":round(cr_s,3)})
md=lead_d.mean(0); ms=lead_s.mean(0); diff=md-ms
try: pw=float(stats.wilcoxon(md,ms).pvalue)
except Exception: pw=1.0
rng=np.random.default_rng(3)
bs=[rng.choice(diff,len(diff),replace=True).mean() for _ in range(1000)]
sp=np.sqrt((md.var(ddof=1)+ms.var(ddof=1))/2)
res={"per_seed":rows,
     "paired_perfire_over5seeds":{"mean_delta_s":float(diff.mean()),
        "ci95":[float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))],
        "p_wilcoxon":pw,"cohens_d":float((md.mean()-ms.mean())/(sp+1e-12)),"n":len(diff)}}
(OUT/"fg_seeds_results.json").write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
