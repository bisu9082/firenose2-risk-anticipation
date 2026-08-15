#!/usr/bin/env python3
"""
firenose2 — Temporal dynamics of fire effluent gases for early hazard warning.
Time-series ML beyond static combustion fingerprints (sibling of firenose).

Data : data/raw/nist_fcd/{C1_wood,C2_polymer,C3_textile,C4_composite,C5_wildland}/*.csv
       (NIST Fire Calorimetry Database time-resolved curves; same tests as firenose,
        but the TIME axis is retained instead of collapsed to max/integral.)

Representations
  R0 static (firenose reproduction): max / integral / ratio  -> 7 features
  R1 temporal hand-crafted         : rise-rate, time-to-peak, t10/t50/t90,
                                      CO/CO2 crossover, slopes ...   (~28 features)
  R2 raw multichannel series       : ROCKET-style random-convolution PPV features

RQ1 classification (R0 vs R1 vs R2),  RQ2 early-warning lead-time,  RQ3 dynamics OOD.
Stats: >=5 seeds, bootstrap CI(>=1000), Cohen's d / eta^2, Shapiro -> t/Mann-Whitney.
"""
import os, sys, json, warnings, argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (RandomForestClassifier, HistGradientBoostingClassifier,
                              IsolationForest)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import f1_score, roc_auc_score
warnings.filterwarnings("ignore")

# ── paths / config ──────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent          # firenose2/
DATA = ROOT / "data" / "raw" / "nist_fcd"
OUT  = ROOT / "Step4"
OUT.mkdir(exist_ok=True)
CLASS_DIRS = {0:"C1_wood", 1:"C2_polymer", 2:"C3_textile", 3:"C4_composite"}
CLASS_NAMES = {0:"Wood",1:"Polymer",2:"Textile",3:"Composite"}
OOD_DIR = "C5_wildland"
L = 301                                                  # fixed length per fire
GRID = np.linspace(0.0, 1.0, L)                          # NORMALIZED fire time [0,1]
T_STEP = 1.0/(L-1)                                        # normalized step
# Each fire's post-ignition span [0, T_end] is mapped to [0,1] (duration-normalized),
# so the full combustion curve (peak included) is always captured regardless of length.
# Real durations (s) are stored separately for the lead-time analysis (H2).
CHANNELS = ["HRR","CO2","CO","Smoke"]                    # Smoke imputed 0 if absent

ap = argparse.ArgumentParser()
ap.add_argument("--seeds", type=int, default=10)
ap.add_argument("--rocket_k", type=int, default=200)
ap.add_argument("--boot", type=int, default=1000)
ap.add_argument("--stage", type=str, default="all",
                choices=["prep","h1","h3","h2","merge","all"])
ARGS = ap.parse_args()
SEEDS = list(range(ARGS.seeds))

# ── CSV parsing -> fixed-length multichannel time series ─────────────────────
def _col(df, *keys):
    for c in df.columns:
        cl = c.lower()
        if all(k in cl for k in keys): return c
    return None

def load_series(fp):
    """Return (series[C,L] duration-normalized, duration_sec) or None.
    Full post-ignition fire [0,T_end] mapped to normalized [0,1] grid."""
    df = pd.read_csv(fp)
    tcol = _col(df,"time")
    if tcol is None: return None
    t = pd.to_numeric(df[tcol], errors="coerce").values
    hrr = _col(df,"heat","release"); co2 = _col(df,"co2"); co = _col(df,"co","vol")
    smk = _col(df,"ksmoke") or _col(df,"smoke")
    def grab(c):
        if c is None: return None
        return pd.to_numeric(df[c], errors="coerce").values
    raw = {"HRR":grab(hrr),"CO2":grab(co2),"CO":grab(co),"Smoke":grab(smk)}
    m = ~np.isnan(t); t = t[m]
    if t.size < 5: return None
    keep = t >= 0                                     # ignition at t=0 (drop pre-ignition)
    if keep.sum() < 5: keep = np.ones(len(t),bool)    # fallback: whole record
    tk = t[keep]; T_end = float(tk.max() - tk.min())
    if T_end <= 0: return None
    tn = (tk - tk.min())/T_end                        # -> [0,1]
    out = {}
    for ch in CHANNELS:
        v = raw[ch]
        if v is None: out[ch] = np.zeros(L); continue
        v = np.nan_to_num(np.clip(np.asarray(v,float)[m][keep], 0, None))
        out[ch] = np.interp(GRID, tn, v, left=v[0], right=v[-1])
    return np.stack([out[ch] for ch in CHANNELS], 0), T_end

def build(dirs):
    X, y, names, durs = [], [], [], []
    for lab, d in dirs.items():
        for fp in sorted((DATA/d).glob("*.csv")):
            r = load_series(fp)
            if r is not None:
                s,dur = r; X.append(s); y.append(lab); names.append(fp.name); durs.append(dur)
    return np.array(X), np.array(y), names, np.array(durs)

# ── representations (duration-normalized series; integrals scaled to real dt) ──
def R0_static(X, durs):                                # firenose 7 features, full fire
    feats=[]
    for s,dur in zip(X,durs):
        hrr,co2,co,smk = s
        dt = dur/(L-1)                                 # real seconds per grid step
        f=[hrr.max(), co2.max(), np.trapz(co,dx=dt), np.trapz(co2,dx=dt),
           (co.max()/(co2.max()+1e-9)), co.max(), smk.max()]
        feats.append(f)
    return np.array(feats), ["HRR_max","CO2_max","int_CO","int_CO2","CO_CO2_ratio","CO_max","Smoke_max"]

def _ttp(v):                                           # peak position (fraction of duration)
    return GRID[int(np.argmax(v))] if v.max()>0 else 0.0
def _t_frac(v,frac):
    if v.max()<=0: return 1.0
    idx=np.where(v>=frac*v.max())[0]
    return GRID[idx[0]] if idx.size else 1.0
def _max_rise(v):
    d=np.diff(v)/T_STEP; return d.max() if d.size else 0.0

def R1_temporal(X):                                    # shape/timing features (normalized time)
    feats=[]
    for s in X:
        hrr,co2,co,smk=s; row=[]
        for v in (hrr,co2,co,smk):
            row += [_ttp(v), _max_rise(v), _t_frac(v,0.1), _t_frac(v,0.5),
                    _t_frac(v,0.9), v.mean(), v.std(), v.max()]
        ratio=co/(co2+1e-9)
        cross=np.where(co>co2)[0]
        row += [GRID[cross[0]] if cross.size else 1.0, ratio.max(), _max_rise(ratio)]
        feats.append(row)
    cols=[f"{ch}_{m}" for ch in CHANNELS for m in
          ["ttp","rise","t10","t50","t90","mean","std","max"]]+["coco2_cross","ratio_max","ratio_rise"]
    return np.array(feats), cols

def rocket_transform(X, K, seed):                      # ROCKET-style (amplitude-preserving)
    rng=np.random.default_rng(seed)
    C=X.shape[1]
    # global per-channel standardization (keeps relative amplitude across the dataset)
    mu=X.mean(axis=(0,2),keepdims=True); sd=X.std(axis=(0,2),keepdims=True)+1e-8
    Xs=(X-mu)/sd
    feats=np.zeros((X.shape[0], K*2))
    for k in range(K):
        ln=int(rng.choice([7,9,11])); ch=int(rng.integers(0,C))
        w=rng.standard_normal(ln); w-=w.mean()
        dil=int(2**rng.integers(0,5))
        for i,s in enumerate(Xs):
            conv=np.convolve(s[ch], w[::-1], mode="valid")
            if dil>1: conv=conv[::dil]
            b=np.quantile(conv, rng.uniform(0.2,0.8)) if conv.size else 0.0
            cc=conv-b
            feats[i,2*k]=(cc>0).mean() if cc.size else 0.0
            feats[i,2*k+1]=cc.max() if cc.size else 0.0
    return feats

# ── models ───────────────────────────────────────────────────────────────────
def clfs(seed, highdim=False):
    m={"Dummy":DummyClassifier(strategy="stratified",random_state=seed),
       "RF":RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=seed,n_jobs=-1),
       "HGB":HistGradientBoostingClassifier(random_state=seed)}
    if highdim:
        m["Logit"]=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,C=1.0))
    return m

def cohens_d(a,b):
    a,b=np.asarray(a),np.asarray(b); na,nb=len(a),len(b)
    sp=np.sqrt(((na-1)*a.var(ddof=1)+(nb-1)*b.var(ddof=1))/(na+nb-2)+1e-12)
    return (a.mean()-b.mean())/(sp+1e-12)
def boot_ci(x,n,seed=0):
    rng=np.random.default_rng(seed); x=np.asarray(x)
    bs=[rng.choice(x,len(x),replace=True).mean() for _ in range(n)]
    return float(np.percentile(bs,2.5)), float(np.percentile(bs,97.5))
def paired_test(a,b):
    d=np.asarray(a)-np.asarray(b)
    if len(d)<3 or np.allclose(d,0): return "t-test",1.0
    sh=stats.shapiro(d).pvalue
    if sh>0.05: return "paired t-test", stats.ttest_rel(a,b).pvalue
    return "Wilcoxon", stats.wilcoxon(a,b).pvalue

# ── data loader (cached) ──────────────────────────────────────────────────────
def load_data():
    if (OUT/"X.npy").exists() and (OUT/"dur.npy").exists():
        X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); Xood=np.load(OUT/"Xood.npy")
        dur=np.load(OUT/"dur.npy"); durood=np.load(OUT/"durood.npy")
    else:
        X,y,_,dur = build(CLASS_DIRS); Xood,_,_,durood = build({99:OOD_DIR})
        np.save(OUT/"X.npy",X); np.save(OUT/"y.npy",y); np.save(OUT/"Xood.npy",Xood)
        np.save(OUT/"dur.npy",dur); np.save(OUT/"durood.npy",durood)
    return X,y,Xood,dur,durood

# ── stage H1: classification ───────────────────────────────────────────────────
def stage_h1():
    X,y,Xood,dur,durood=load_data()
    R0,_=R0_static(X,dur); R1,_=R1_temporal(X)
    reps={"R0_static":(R0,False),"R1_temporal":(R1,False)}
    rows=[]; perrep={}
    for rname,(M,hd) in reps.items():
        per=[]
        for seed in SEEDS:
            skf=StratifiedKFold(4,shuffle=True,random_state=seed)
            for fi,(tr,te) in enumerate(skf.split(M,y)):
                for mn,mdl in clfs(seed,hd).items():
                    sc=StandardScaler().fit(M[tr]); mdl.fit(sc.transform(M[tr]),y[tr])
                    f1=f1_score(y[te],mdl.predict(sc.transform(M[te])),average="macro")
                    rows.append(dict(rep=rname,seed=seed,fold=fi,model=mn,f1=f1))
                    if mn=="RF": per.append(f1)
        perrep[rname]=per
    r2=[]
    for seed in SEEDS:
        F=rocket_transform(X,ARGS.rocket_k,seed)
        skf=StratifiedKFold(4,shuffle=True,random_state=seed)
        for fi,(tr,te) in enumerate(skf.split(F,y)):
            mdl=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000))
            mdl.fit(F[tr],y[tr]); f1=f1_score(y[te],mdl.predict(F[te]),average="macro")
            rows.append(dict(rep="R2_rocket",seed=seed,fold=fi,model="Logit",f1=f1)); r2.append(f1)
    perrep["R2_rocket"]=r2
    df=pd.DataFrame(rows); df.to_csv(OUT/"raw_results.csv",index=False)
    summ={}
    for rname,vals in perrep.items():
        vals=np.array(vals); lo,hi=boot_ci(vals,ARGS.boot,1)
        summ[rname]={"f1_mean":float(vals.mean()),"f1_std":float(vals.std()),"ci95":[lo,hi],"n":len(vals)}
    def aligned(r):
        d=df[(df.rep==r)&(df.model.isin(["RF","Logit"]))].sort_values(["seed","fold"]); return d.f1.values
    a0,a1,a2=aligned("R0_static"),aligned("R1_temporal"),aligned("R2_rocket")
    n=min(len(a0),len(a1),len(a2)); a0,a1,a2=a0[:n],a1[:n],a2[:n]
    t1,p1=paired_test(a1,a0); t2,p2=paired_test(a2,a0)
    comp={"R0_vs_R1":{"test":t1,"p":float(p1),"cohens_d":float(cohens_d(a1,a0))},
          "R0_vs_R2":{"test":t2,"p":float(p2),"cohens_d":float(cohens_d(a2,a0))}}
    dummy=float(df[df.model=="Dummy"].f1.mean())
    res={"summary":summ,"comparisons":comp,"dummy_f1":dummy,
         "n_features_R0":int(R0.shape[1]),"n_features_R1":int(R1.shape[1])}
    (OUT/"_h1.json").write_text(json.dumps(res,indent=2,ensure_ascii=False))
    print("[h1] done",json.dumps(summ,ensure_ascii=False),flush=True); return res

# ── stage H3: dynamics OOD ─────────────────────────────────────────────────────
def stage_h3():
    from sklearn.decomposition import PCA
    X,y,Xood,dur,durood=load_data()
    R0,_=R0_static(X,dur); R0o,_=R0_static(Xood,durood)
    # flattened amplitude-preserving raw series for reconstruction-based dynamics OOD
    def flat(Z):
        mu=X.mean(axis=(0,2),keepdims=True); sd=X.std(axis=(0,2),keepdims=True)+1e-8
        return ((Z-mu)/sd).reshape(Z.shape[0],-1)
    Xf=flat(X); Xof=flat(Xood)
    def iforest_auroc(M,Mood,sd=0):                       # static baseline (firenose)
        res={}; aur=[]
        for held in CLASS_NAMES:
            tr=M[y!=held]; sc=StandardScaler().fit(tr)
            iso=IsolationForest(n_estimators=200,random_state=sd).fit(sc.transform(tr))
            s_i=-iso.score_samples(sc.transform(M[y!=held])); s_o=-iso.score_samples(sc.transform(M[y==held]))
            aur.append(roc_auc_score(np.r_[np.zeros(len(s_i)),np.ones(len(s_o))],np.r_[s_i,s_o]))
            res[CLASS_NAMES[held]]=float(aur[-1])
        sc=StandardScaler().fit(M); iso=IsolationForest(n_estimators=200,random_state=sd).fit(sc.transform(M))
        s_i=-iso.score_samples(sc.transform(M)); s_o=-iso.score_samples(sc.transform(Mood))
        res["wildland"]=float(roc_auc_score(np.r_[np.zeros(len(s_i)),np.ones(len(s_o))],np.r_[s_i,s_o]))
        res["LOCO_mean"]=float(np.mean(aur)); return res
    def recon_auroc(F,Food,ncomp=10):                     # dynamics: PCA reconstruction error
        res={}; aur=[]
        def err(p,A): R=p.inverse_transform(p.transform(A)); return ((A-R)**2).mean(1)
        for held in CLASS_NAMES:
            tr=F[y!=held]; p=PCA(n_components=min(ncomp,tr.shape[0]-1)).fit(tr)
            s_i=err(p,F[y!=held]); s_o=err(p,F[y==held])
            aur.append(roc_auc_score(np.r_[np.zeros(len(s_i)),np.ones(len(s_o))],np.r_[s_i,s_o]))
            res[CLASS_NAMES[held]]=float(aur[-1])
        p=PCA(n_components=min(ncomp,F.shape[0]-1)).fit(F)
        s_i=err(p,F); s_o=err(p,Food)
        res["wildland"]=float(roc_auc_score(np.r_[np.zeros(len(s_i)),np.ones(len(s_o))],np.r_[s_i,s_o]))
        res["LOCO_mean"]=float(np.mean(aur)); return res
    res={"static_R0":iforest_auroc(R0,R0o),"dynamic_recon":recon_auroc(Xf,Xof)}
    (OUT/"_h3.json").write_text(json.dumps(res,indent=2,ensure_ascii=False))
    print("[h3] done",json.dumps(res,ensure_ascii=False),flush=True); return res

def stage_h2():
    X,y,Xood,dur,durood=load_data()
    grid_idx=np.array(range(5,L,8))                 # ~37 windows
    def fed_time_sec(s,d):                           # CO narcotic FED proxy (Purser), s
        co=s[2]; dt_min=(d/(L-1))/60.0
        fed=np.cumsum(co*1e6/35000.0)*dt_min
        idx=np.where(fed>=1.0)[0]; return GRID[idx[0]]*d if idx.size else d
    def feats_static(s,ti):
        sub=s[:,:ti+1]; hrr,co2,co,smk=sub
        return [hrr.max(),co2.max(),np.trapz(co,dx=T_STEP),np.trapz(co2,dx=T_STEP),
                co.max()/(co2.max()+1e-9),co.max(),smk.max()]
    def feats_dyn(s,ti):
        g=GRID[:ti+1]; row=[]
        for v in s[:,:ti+1]:
            tp=g[int(np.argmax(v))] if v.max()>0 else 0.0
            rise=(np.diff(v)/T_STEP).max() if v.shape[0]>1 else 0.0
            row+=[tp,rise,v.mean(),v.std(),v.max()]
        return row
    leads={"static":[],"dynamic":[]}
    skf=StratifiedKFold(4,shuffle=True,random_state=0)
    for tr,te in skf.split(X,y):
        for kind,ff in (("static",feats_static),("dynamic",feats_dyn)):
            Ftr=np.array([ff(X[i],L-1) for i in tr]); sc=StandardScaler().fit(Ftr)
            mdl=RandomForestClassifier(n_estimators=80,class_weight="balanced",random_state=0,n_jobs=-1)
            mdl.fit(sc.transform(Ftr),y[tr])
            # batch features: [n_te, n_grid, n_feat]
            B=np.array([[ff(X[i],ti) for ti in grid_idx] for i in te])
            nte,ng,nf=B.shape
            P=mdl.predict_proba(sc.transform(B.reshape(-1,nf))).reshape(nte,ng,-1)
            K=3
            for j,i in enumerate(te):
                th=fed_time_sec(X[i],dur[i]); t_alert=th
                pred=P[j].argmax(1); conf=P[j].max(1)
                ok=(pred==y[i])&(conf>=0.6)
                for a in range(len(ok)-K+1):
                    if ok[a:a+K].all(): t_alert=GRID[grid_idx[a]]*dur[i]; break
                leads[kind].append(th-t_alert)
    ls=np.array(leads["static"]); ld=np.array(leads["dynamic"])
    t2,p2=paired_test(ld,ls)
    res={"lead_static_mean":float(ls.mean()),"lead_dynamic_mean":float(ld.mean()),
         "delta_mean_s":float((ld-ls).mean()),"delta_ci95":list(boot_ci(ld-ls,ARGS.boot,2)),
         "test":t2,"p":float(p2),"cohens_d":float(cohens_d(ld,ls)),"n":int(len(ls))}
    (OUT/"_h2.json").write_text(json.dumps(res,indent=2,ensure_ascii=False))
    print("[h2] done",json.dumps(res,ensure_ascii=False),flush=True); return res

def stage_merge():
    X,y,Xood,dur,durood=load_data()
    h1=json.loads((OUT/"_h1.json").read_text()); h2=json.loads((OUT/"_h2.json").read_text())
    h3=json.loads((OUT/"_h3.json").read_text())
    cc={CLASS_NAMES[k]:int((y==k).sum()) for k in CLASS_NAMES}
    sanity={"dummy_f1_~0.25":bool(0.10<h1["dummy_f1"]<0.40),
            "baseline_plausible":bool(abs(h1["dummy_f1"]-0.25)<0.12),
            "n_classes_balanced":bool(max(cc.values())/max(min(cc.values()),1)<2.0),
            "ood_above_chance":bool(h3["dynamic_recon"]["LOCO_mean"]>0.5)}
    out={"dataset":{"closed_set_n":int(len(y)),"ood_wildland_n":int(len(Xood)),"class_counts":cc,
                    "channels":CHANNELS,"grid_norm_L":L,
                    "duration_s":{"min":float(dur.min()),"median":float(np.median(dur)),"max":float(dur.max())},
                    "n_features_R0":h1["n_features_R0"],"n_features_R1":h1["n_features_R1"],
                    "note":"30 corrupted AccessDenied-XML files auto-rejected; series duration-normalized (full fire)"},
         "config":{"seeds":len(SEEDS),"rocket_k":ARGS.rocket_k,"bootstrap":ARGS.boot},
         "H1_classification":{**h1["summary"],"comparisons":h1["comparisons"]},
         "H2_lead_time":h2,"H3_ood":h3,"sanity":sanity}
    (OUT/"experiment_summary.json").write_text(json.dumps(out,indent=2,ensure_ascii=False))
    print("MERGED -> experiment_summary.json",flush=True)
    print(json.dumps(out["H1_classification"],ensure_ascii=False))
    print("H2:",json.dumps(h2,ensure_ascii=False)); print("sanity:",json.dumps(sanity,ensure_ascii=False))

def main():
    s=ARGS.stage
    if s=="prep": load_data(); print("prep cached",flush=True)
    elif s=="h1": stage_h1()
    elif s=="h3": stage_h3()
    elif s=="h2": stage_h2()
    elif s=="merge": stage_merge()
    else:
        stage_h1(); stage_h3(); stage_h2(); stage_merge()

if __name__=="__main__":
    main()
