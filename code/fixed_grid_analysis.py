#!/usr/bin/env python3
"""firenose2 — C1 defense: FIXED-TIME evaluation grid (deployable schedule).
Windows at t = 60,120,...,3600 s (no duration knowledge). Features in real-time
units. Re-runs H2 lead-time and hazard-anticipation. Output: fixed_grid_results.json
"""
import numpy as np, json
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from scipy import stats

OUT=Path(__file__).resolve().parent
L=301; GRID=np.linspace(0,1,L)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
NAMES=["Wood","Polymer","Textile","Composite"]
TGRID=np.arange(60,3601,60.0)   # fixed seconds, 60 windows max
K=3; TH=0.6

def fed_series(s,d):
    co=s[2]; dt_min=(d/(L-1))/60.0
    return np.cumsum(co*1e6/35000.0)*dt_min
def fed_time_sec(s,d):
    f=fed_series(s,d); i=np.where(f>=1.0)[0]
    return (GRID[i[0]]*d, True) if i.size else (d, False)

def idx_at(t,d): return min(int(t/d*(L-1)), L-1)
def f_dyn_real(s,ix,d):
    ts=GRID[:ix+1]*d; row=[]
    for v in s[:,:ix+1]:
        tp=ts[int(np.argmax(v))] if v.max()>0 else 0.0
        dv=np.diff(v); dt=np.diff(ts); rise=(dv/np.maximum(dt,1e-9)).max() if dv.size else 0.0
        row+=[tp,rise,v.mean(),v.std(),v.max()]
    return row
def f_static_real(s,ix,d):
    dt=d/(L-1); sub=s[:,:ix+1]; hrr,co2,co,smk=sub
    return [hrr.max(),co2.max(),np.trapz(co,dx=dt),np.trapz(co2,dx=dt),
            co.max()/(co2.max()+1e-9),co.max(),smk.max()]

haz=np.zeros(len(y)); reach=np.zeros(len(y),bool)
for i in range(len(y)): haz[i],reach[i]=fed_time_sec(X[i],dur[i])

def stream_probs(ff,nf):
    P=[[None]*0 for _ in range(len(y))]
    skf=StratifiedKFold(4,shuffle=True,random_state=0)
    Pout=[None]*len(y)
    for tr,te in skf.split(X,y):
        Ftr=np.array([ff(X[i],L-1,dur[i]) for i in tr]); sc=StandardScaler().fit(Ftr)
        mdl=RandomForestClassifier(n_estimators=200,class_weight="balanced",
                                   random_state=0,n_jobs=-1).fit(sc.transform(Ftr),y[tr])
        for i in te:
            tg=TGRID[TGRID<=dur[i]]
            if tg.size==0: Pout[i]=(np.zeros((0,4)),tg); continue
            B=np.array([ff(X[i],idx_at(t,dur[i]),dur[i]) for t in tg])
            Pout[i]=(mdl.predict_proba(sc.transform(B)),tg)
    return Pout

def cohens_d(a,b):
    a,b=np.asarray(a),np.asarray(b); na,nb=len(a),len(b)
    sp=np.sqrt(((na-1)*a.var(ddof=1)+(nb-1)*b.var(ddof=1))/(na+nb-2)+1e-12)
    return (a.mean()-b.mean())/(sp+1e-12)
def boot_ci(x,n=1000,seed=2):
    rng=np.random.default_rng(seed)
    bs=[rng.choice(x,len(x),replace=True).mean() for _ in range(n)]
    return [float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5))]

# ---- H2 analog: correct sustained call lead ----
Pd=stream_probs(f_dyn_real,20); Ps=stream_probs(f_static_real,7)
def leads_of(P):
    ld=np.zeros(len(y)); tcall=np.full(len(y),np.nan)
    for i in range(len(y)):
        pp,tg=P[i]
        if pp.shape[0]==0: continue
        ok=(pp.argmax(1)==y[i])&(pp.max(1)>=TH)
        for a in range(len(ok)-K+1):
            if ok[a:a+K].all():
                tcall[i]=tg[a]; ld[i]=max(haz[i]-tg[a],0.0); break
    return ld,tcall
ld_d,tc_d=leads_of(Pd); ld_s,tc_s=leads_of(Ps)
diff=ld_d-ld_s
try: pw=stats.wilcoxon(ld_d,ld_s).pvalue
except Exception: pw=1.0
H2={"lead_static_mean":float(ld_s.mean()),"lead_dynamic_mean":float(ld_d.mean()),
    "delta_mean_s":float(diff.mean()),"delta_ci95":boot_ci(diff),
    "p_wilcoxon":float(pw),"cohens_d":float(cohens_d(ld_d,ld_s))}

# ---- anticipation analog ----
called=~np.isnan(tc_d); before=called&(tc_d<haz)
ANT={"call_rate":float(called.mean()),"call_before_tenability_rate":float(before.mean()),
     "median_call_time_s":float(np.nanmedian(tc_d)),
     "median_margin_s":float(np.median((haz-tc_d)[before])) if before.any() else None,
     "per_class_before":{NAMES[k]:float((before&(y==k)).sum()/(y==k).sum()) for k in range(4)}}

# ---- hazard-weighted alert (no ground truth), coverage-matched ----
fedT0=np.array([np.interp(300.0,GRID*dur[i],fed_series(X[i],dur[i])) for i in range(len(y))])
w=np.array([np.median(fedT0[y==k]) for k in range(4)]); wn=w/w.max()
def alert_leads(scorefn,thr):
    ld=np.full(len(y),np.nan)
    for i in range(len(y)):
        pp,tg=Pd[i]
        if pp.shape[0]==0: continue
        sc=scorefn(pp); ok=sc>=thr
        for a in range(len(ok)-K+1):
            if ok[a:a+K].all(): ld[i]=haz[i]-tg[a]; break
    return ld
lp=alert_leads(lambda p:p.max(1),TH); rate_p=float(np.isfinite(lp).mean())
best=None
for th in np.arange(0.30,0.96,0.01):
    lh=alert_leads(lambda p:p@wn,th); r=float(np.isfinite(lh).mean())
    if best is None or abs(r-rate_p)<abs(best[1]-rate_p): best=(th,r,lh)
th_hz,rate_hz,lh=best
HZ={"plain":{"theta":TH,"alert_rate":rate_p,"median_lead_s":float(np.nanmedian(lp))},
    "hazard_weighted":{"theta":float(th_hz),"alert_rate":rate_hz,
                       "median_lead_s":float(np.nanmedian(lh))},
    "weights_median_FED300":{NAMES[k]:float(w[k]) for k in range(4)},
    "rank":[NAMES[k] for k in np.argsort(-w)]}

out={"config":{"grid":"fixed 60 s steps, 60..3600 s","K":K,"theta":TH,
     "note":"fully causal schedule: no duration knowledge; features in real-time units"},
     "fed_reach_rate":float(reach.mean()),
     "H2_fixed":H2,"anticipation_fixed":ANT,"hazard_weighted_fixed":HZ}
(OUT/"fixed_grid_results.json").write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps(out,indent=2,ensure_ascii=False))
