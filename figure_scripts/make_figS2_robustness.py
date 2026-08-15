import numpy as np, json, sys, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,"Step4"); import analysis_main as A
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import f1_score
import pandas as pd
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,
 'axes.labelsize':22,'xtick.labelsize':15,'ytick.labelsize':15,'legend.fontsize':15,'savefig.dpi':300})
def pl(ax,t): ax.text(-0.02,1.18,t,transform=ax.transAxes,fontsize=28,fontweight='bold',ha='left',va='top')
GST="#9AA0A6"; GDY="#2E8B8B"; ACC="#C94F4A"; CH=["HRR","CO2","CO","Smoke"]
L=A.L; G=A.GRID
X,y,Xood,dur,durood=A.load_data()
def cvf1(M,seed=0):
    Ms=StandardScaler().fit_transform(M)
    yp=cross_val_predict(RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=seed,n_jobs=-1),
                         Ms,y,cv=StratifiedKFold(4,shuffle=True,random_state=seed))
    return f1_score(y,yp,average="macro")
def boot_ci(x,n=1000,seed=1):
    rng=np.random.default_rng(seed); x=np.asarray(x)
    bs=[rng.choice(x,len(x),replace=True).mean() for _ in range(n)]; return np.percentile(bs,2.5),np.percentile(bs,97.5)

fig,ax=plt.subplots(2,2,figsize=(16,12.5),constrained_layout=True)

# ---- (a) threshold theta sensitivity of lead-time gain ----
a=ax[0,0]
def fed_time_sec(s,d):
    co=s[2]; dt_min=(d/(L-1))/60.0; fed=np.cumsum(co*1e6/35000.0)*dt_min
    idx=np.where(fed>=1.0)[0]; return G[idx[0]]*d if idx.size else d
def f_static(s,ti):
    sub=s[:,:ti+1]; hrr,co2,co,smk=sub
    return [hrr.max(),co2.max(),np.trapz(co,dx=A.T_STEP),np.trapz(co2,dx=A.T_STEP),co.max()/(co2.max()+1e-9),co.max(),smk.max()]
def f_dyn(s,ti):
    g=G[:ti+1]; row=[]
    for v in s[:,:ti+1]:
        tp=g[int(np.argmax(v))] if v.max()>0 else 0.0
        rise=(np.diff(v)/A.T_STEP).max() if v.shape[0]>1 else 0.0
        row+=[tp,rise,v.mean(),v.std(),v.max()]
    return row
grid_idx=np.array(range(5,L,8)); haz=np.array([fed_time_sec(X[i],dur[i]) for i in range(len(y))])
# precompute P(true) per fire for static & dynamic (seed0 folds)
Ptrue={"static":{}, "dynamic":{}}; skf=StratifiedKFold(4,shuffle=True,random_state=0)
for tr,te in skf.split(X,y):
    for kind,ff in (("static",f_static),("dynamic",f_dyn)):
        Ftr=np.array([ff(X[i],L-1) for i in tr]); sc=StandardScaler().fit(Ftr)
        mdl=RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=0,n_jobs=-1).fit(sc.transform(Ftr),y[tr])
        Bm=np.array([[ff(X[i],ti) for ti in grid_idx] for i in te]); nte,ng,nf=Bm.shape
        Pm=mdl.predict_proba(sc.transform(Bm.reshape(-1,nf))).reshape(nte,ng,-1)
        for j,i in enumerate(te): Ptrue[kind][i]=Pm[j]
thetas=[0.4,0.5,0.6,0.7,0.8]; Kc=3
dmean=[]; dlo=[]; dhi=[]
for th in thetas:
    leads={"static":np.zeros(len(y)),"dynamic":np.zeros(len(y))}
    for kind in ("static","dynamic"):
        for i in range(len(y)):
            Pm=Ptrue[kind][i]; pred=Pm.argmax(1); conf=Pm.max(1); ok=(pred==y[i])&(conf>=th); ta=haz[i]
            for aa in range(ng-Kc+1):
                if ok[aa:aa+Kc].all(): ta=G[grid_idx[aa]]*dur[i]; break
            leads[kind][i]=haz[i]-ta
    dd=leads["dynamic"]-leads["static"]; dmean.append(dd.mean()); lo,hi=boot_ci(dd); dlo.append(lo); dhi.append(hi)
dmean=np.array(dmean)
a.plot(thetas,dmean,'-o',color=GDY,lw=3,ms=11,zorder=4)
a.fill_between(thetas,dlo,dhi,color=GDY,alpha=0.2)
a.axhline(0,ls=':',color='#aaa',lw=1.5)
a.axvline(0.6,ls='--',color=ACC,lw=1.8); a.text(0.6,a.get_ylim()[1],"  used (0.6)",color=ACC,fontsize=13,va='top')
a.set_xlabel("Alert confidence threshold  θ"); a.set_ylabel("Δ lead time (s)")
a.set_title("Robust to threshold choice",fontsize=16); pl(a,"A")

# ---- (b) channel ablation on classification (R1) ----
b=ax[1,0] if False else ax[0,1]
R1full,_=A.R1_temporal(X); f_full=cvf1(R1full)
drops=[]
for ci,ch in enumerate(CH):
    Xz=X.copy(); Xz[:,ci,:]=0.0; Rz,_=A.R1_temporal(Xz); drops.append(cvf1(Rz))
drops=np.array(drops)
xk=np.arange(len(CH))
b.axhline(f_full,ls='--',color=GDY,lw=2); b.text(len(CH)-0.5,f_full+0.008,f"full R1 = {f_full:.3f}",color=GDY,fontsize=13,ha='right')
bars=b.bar(xk,drops,color="#B98E6E",edgecolor='black',lw=1.0,width=0.6)
for i in range(len(CH)):
    d_=drops[i]-f_full; b.text(xk[i],drops[i]+0.008,f"{d_:+.3f}",ha='center',fontsize=13,color=(ACC if d_<-0.01 else "#666"),fontweight='bold')
b.set_xticks(xk); b.set_xticklabels([f"− {c}" for c in CH],fontsize=15); b.set_ylabel("Macro-F1 (channel removed)")
b.set_ylim(0,max(f_full,drops.max())+0.08); b.set_title("Channel ablation",fontsize=16); pl(b,"B")

# ---- (c) observation-window: F1 vs fraction of fire seen ----
c=ax[1,0]
fracs=[0.15,0.25,0.35,0.5,0.65,0.8,1.0]
def feat_static_all(ti): return np.array([f_static(X[i],ti) for i in range(len(y))])
def feat_dyn_all(ti): return np.array([f_dyn(X[i],ti) for i in range(len(y))])
fs_s=[]; fs_d=[]
for fr in fracs:
    ti=max(5,int(fr*(L-1))); fs_s.append(cvf1(feat_static_all(ti))); fs_d.append(cvf1(feat_dyn_all(ti)))
c.plot(np.array(fracs)*100,fs_s,'-o',color=GST,lw=3,ms=9,label="Static (R0)")
c.plot(np.array(fracs)*100,fs_d,'-o',color=GDY,lw=3,ms=9,label="Dynamic (R1)")
c.set_xlabel("Fire observed (%)"); c.set_ylabel("Macro-F1")
c.legend(frameon=False,loc='lower right'); c.set_title("Early classification vs window",fontsize=16); pl(c,"C")

# ---- (d) classifier-agnostic: R1>R0 across classifiers ----
d=ax[1,1]
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
R0f,_=A.R0_static(X,dur); R1f,_=A.R1_temporal(X)
def cvf1_m(M,mk):
    Ms=StandardScaler().fit_transform(M)
    if mk=="RF": mdl=RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=0,n_jobs=-1)
    elif mk=="HGB": mdl=HistGradientBoostingClassifier(random_state=0)
    else: mdl=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000))
    yp=cross_val_predict(mdl,Ms,y,cv=StratifiedKFold(4,shuffle=True,random_state=0)); return f1_score(y,yp,average="macro")
mks=["RF","HGB","Logit"]
r0=[cvf1_m(R0f,m) for m in mks]; r1=[cvf1_m(R1f,m) for m in mks]
xk=np.arange(3); w=0.38
d.bar(xk-w/2,r0,w,label="R0 static",color=GST,edgecolor='black',lw=1.0)
d.bar(xk+w/2,r1,w,label="R1 temporal",color=GDY,edgecolor='black',lw=1.0)
for i in range(3):
    d.text(xk[i]+w/2,r1[i]+0.012,f"+{r1[i]-r0[i]:.02f}",ha='center',fontsize=13,color="#2E7D6B",fontweight='bold')
d.set_xticks(xk); d.set_xticklabels(mks,fontsize=15); d.set_ylabel("Macro-F1"); d.set_ylim(0,0.85)
d.legend(frameon=False,loc='upper right'); d.set_title("Advantage holds across classifiers",fontsize=15); pl(d,"D")

fig.savefig("figure/FigS2_Robustness.png",dpi=300,bbox_inches='tight',facecolor='white')
print("saved Fig4; theta Δ:",np.round(dmean,0),"chan drops:",np.round(drops,3),"full",round(f_full,3),"window F1 dyn:",np.round(fs_d,3))
