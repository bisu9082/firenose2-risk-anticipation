#!/usr/bin/env python3
"""SI extras: smoke availability, hazard-weighted threshold sweep, HCN scenario."""
import numpy as np, json
from pathlib import Path
OUT=Path("Step4")
L=301; GRID=np.linspace(0,1,L)
X=np.load(OUT/"X.npy"); y=np.load(OUT/"y.npy"); dur=np.load(OUT/"dur.npy")
z=np.load(OUT/"fg_fig_arrays.npz")
Pd,TG,nw,haz,t_call,w=z["Pd"],z["TG"],z["nw"],z["haz"],z["t_call"],z["w"]
NAMES=["Wood","Polymer","Textile","Composite"]; K=3
# 1) smoke availability (channel 3 all-zero == absent)
avail=(X[:,3,:].max(1)>0)
smoke={NAMES[k]:{"available":int((avail&(y==k)).sum()),"n":int((y==k).sum())} for k in range(4)}
smoke["overall"]=float(avail.mean())
# 2) hazard-weighted threshold sweep
wn=w/w.max()
def alerts(score,thr):
    ld=np.full(len(y),np.nan)
    for i in range(len(y)):
        s=score[i,:nw[i]]
        if not len(s): continue
        ok=s>=thr
        for a in range(len(ok)-K+1):
            if ok[a:a+K].all(): ld[i]=haz[i]-TG[a]; break
    return ld
hz=np.einsum("itc,c->it",Pd,wn)
sweep=[]
for th in np.arange(0.35,0.96,0.05):
    ld=alerts(hz,th)
    sweep.append({"theta":round(float(th),2),"alert_rate":round(float(np.isfinite(ld).mean()),3),
                  "median_lead_s":round(float(np.nanmedian(ld)),0) if np.isfinite(ld).any() else None})
# 3) HCN sensitivity scenario: class-wise tenability scaling (literature-motivated)
called=~np.isnan(t_call)
def scenario(alpha):  # alpha per class multiplier on t_haz
    th2=haz*np.array([alpha[NAMES[y[i]]] for i in range(len(y))])
    before=called&(t_call<th2)
    return {"before_tenability_rate":round(float(before.mean()),3),
            "median_margin_s":round(float(np.median((th2-t_call)[before])),0) if before.any() else None}
scen={"baseline_CO_only":scenario({n:1.0 for n in NAMES}),
      "moderate_HCN (Polymer,Textile x0.75)":scenario({"Wood":1.0,"Polymer":0.75,"Textile":0.75,"Composite":0.9}),
      "severe_HCN (Polymer,Textile x0.50)":scenario({"Wood":1.0,"Polymer":0.5,"Textile":0.5,"Composite":0.75})}
out={"smoke_availability":smoke,"hz_threshold_sweep":sweep,"hcn_scenarios":scen}
(OUT/"si_extras.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
