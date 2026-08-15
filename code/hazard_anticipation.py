#!/usr/bin/env python3
"""
firenose2 Act-3: Hazard-anticipation analysis.
Couples MEASURED streaming class probabilities with (i) MEASURED class FED hazard
weights and (ii) LITERATURE class->toxic-species mapping (kept separate; no circularity).

Outputs: Step4/hazard_anticipation.json (+ per-fire arrays npz for Fig5)
"""
import numpy as np, json, sys
sys.path.insert(0,".")
import analysis_main as A
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold

L=A.L; G=A.GRID; TH=0.6; K=3
NAMES=["Wood","Polymer","Textile","Composite"]
X,y,Xood,dur,durood=A.load_data()

# ---- literature layer (categorical; sources in data/literature_yields) ----
# N%: MDF 3.69 / PVC Cl->HCl 0.585 g/g / PU 8.22, PIR 6.15 / blended fabric 16.7 (purser2008hcn T1; hull2008hcl; stec2008fivelab)
SPECIES_MAP={
 "Wood":      {"CO":"High","HCN":"Low","HCl":"-","Acrolein":"Med"},     # cellulosic; aldehydes on smouldering
 "Polymer":   {"CO":"High","HCN":"Med-High","HCl":"High","Acrolein":"-"}, # PU/PIR N-rich; PVC Cl-rich
 "Textile":   {"CO":"Med","HCN":"High","HCl":"-","Acrolein":"-"},        # blended fabric N 16.7%
 "Composite": {"CO":"Med","HCN":"Med","HCl":"Med","Acrolein":"-"},       # cables(PVC)+PIR facers
}

# ---- measured layer: streaming P(c|t) with dynamic features (fold-held-out) ----
def f_dyn(s,ti):
    g=G[:ti+1]; row=[]
    for v in s[:,:ti+1]:
        tp=g[int(np.argmax(v))] if v.max()>0 else 0.0
        rise=(np.diff(v)/A.T_STEP).max() if v.shape[0]>1 else 0.0
        row+=[tp,rise,v.mean(),v.std(),v.max()]
    return row
def fed_series(s,d):
    co=s[2]; dt_min=(d/(L-1))/60.0
    return np.cumsum(co*1e6/35000.0)*dt_min          # FED(t), Purser-style CO dose
def fed_time_sec(s,d):
    fed=fed_series(s,d); idx=np.where(fed>=1.0)[0]
    return G[idx[0]]*d if idx.size else d

grid_idx=np.array(range(5,L,8)); ng=len(grid_idx)
haz=np.array([fed_time_sec(X[i],dur[i]) for i in range(len(y))])
P=np.zeros((len(y),ng,4))
skf=StratifiedKFold(4,shuffle=True,random_state=0)
for tr,te in skf.split(X,y):
    Ftr=np.array([f_dyn(X[i],L-1) for i in tr]); sc=StandardScaler().fit(Ftr)
    mdl=RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=0,n_jobs=-1).fit(sc.transform(Ftr),y[tr])
    B=np.array([[f_dyn(X[i],ti) for ti in grid_idx] for i in te]); nte=len(te)
    P[te]=mdl.predict_proba(sc.transform(B.reshape(-1,B.shape[-1]))).reshape(nte,ng,4)

# ---- (A) speciation-anticipation: sustained correct class call ----
t_call=np.full(len(y),np.nan)
for i in range(len(y)):
    pred=P[i].argmax(1); conf=P[i].max(1); ok=(pred==y[i])&(conf>=TH)
    for a in range(ng-K+1):
        if ok[a:a+K].all(): t_call[i]=G[grid_idx[a]]*dur[i]; break
called=~np.isnan(t_call)
before=called & (t_call<haz)
resA={"call_rate":float(called.mean()),
      "call_before_tenability_rate":float(before.mean()),
      "median_call_time_s":float(np.nanmedian(t_call)),
      "median_margin_s":float(np.nanmedian((haz-t_call)[before])) if before.any() else None,
      "per_class":{}}
for k in range(4):
    m=y==k
    resA["per_class"][NAMES[k]]={
      "call_rate":float((called&m).sum()/m.sum()),
      "before_tenability_rate":float((before&m).sum()/m.sum()),
      "median_call_time_s":float(np.nanmedian(t_call[m])) if np.isfinite(t_call[m]).any() else None}

# ---- (B) hazard-weighted alert: measured class FED weights ----
T0=300.0  # fixed observation horizon (s) for class hazard weight
fedT0=np.zeros(len(y))
for i in range(len(y)):
    fs=fed_series(X[i],dur[i]); tsec=G*dur[i]
    fedT0[i]=np.interp(T0,tsec,fs)
w=np.array([np.median(fedT0[y==k]) for k in range(4)])
w_norm=w/w.sum()
resB_weights={NAMES[k]:{"median_FED_at_300s":float(w[k]),"weight":float(w_norm[k])} for k in range(4)}

def alert_time(scores,thr):
    ok=scores>=thr; 
    for a in range(len(ok)-K+1):
        if ok[a:a+K].all(): return a
    return None
# plain confidence alert vs hazard-weighted alert (threshold matched by median alert coverage)
lead_plain=np.full(len(y),np.nan); lead_hz=np.full(len(y),np.nan)
hzscore=np.einsum("itc,c->it",P,w/w.max())     # scale-free
for i in range(len(y)):
    a1=alert_time(P[i].max(1)*( (P[i].argmax(1)==y[i]).astype(float)+ (P[i].argmax(1)!=y[i])*1.0 ),TH)  # plain conf (class-agnostic)
    a2=alert_time(hzscore[i],0.35)
    if a1 is not None: lead_plain[i]=haz[i]-G[grid_idx[a1]]*dur[i]
    if a2 is not None: lead_hz[i]=haz[i]-G[grid_idx[a2]]*dur[i]
# stratify hazard-weighted alert benefit by true-class hazard rank (Polymer highest w?)
order=np.argsort(-w)
resB={"weights":resB_weights,"hazard_rank_measured":[NAMES[k] for k in order],
      "alert_rate_plain":float(np.isfinite(lead_plain).mean()),
      "alert_rate_hz":float(np.isfinite(lead_hz).mean()),
      "median_lead_plain_s":float(np.nanmedian(lead_plain)),
      "median_lead_hz_s":float(np.nanmedian(lead_hz)),
      "per_class_lead_hz":{NAMES[k]:float(np.nanmedian(lead_hz[y==k])) for k in range(4)}}

out={"config":{"theta":TH,"sustainK":K,"T0_s":T0,"note":"weights=MEASURED median FED@300s per class; species map=LITERATURE categorical"},
     "A_speciation_anticipation":resA,"B_hazard_weighted_alert":resB,
     "species_map_literature":SPECIES_MAP}
open("hazard_anticipation.json","w").write(json.dumps(out,indent=2,ensure_ascii=False))
np.savez("hazard_anticipation_arrays.npz",P=P,grid_idx=grid_idx,haz=haz,t_call=t_call,
         lead_plain=lead_plain,lead_hz=lead_hz,w=w,dur=dur,y=y)
print("A:",json.dumps(resA["per_class"],ensure_ascii=False))
print("A summary: call %.2f beforeTen %.2f medianCall %.0fs margin %.0fs"%(
  resA["call_rate"],resA["call_before_tenability_rate"],resA["median_call_time_s"],resA["median_margin_s"] or -1))
print("B weights:",{k:round(v["median_FED_at_300s"],3) for k,v in resB_weights.items()})
print("B: rank",resB["hazard_rank_measured"],"medianLead plain/hz %.0f/%.0f"%(resB["median_lead_plain_s"],resB["median_lead_hz_s"]))
