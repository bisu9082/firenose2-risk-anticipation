import numpy as np, json, sys, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,"Step4")
import analysis_main as A
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import confusion_matrix
import pandas as pd
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,
 'axes.labelsize':22,'xtick.labelsize':15,'ytick.labelsize':15,'legend.fontsize':15,'savefig.dpi':300})
def pl(ax,t): ax.text(-0.02,1.18,t,transform=ax.transAxes,fontsize=28,fontweight='bold',ha='left',va='top')
NAMES=["Wood","Polymer","Textile","Composite"]; CLS=["#C94F4A","#E8943A","#4AACB0","#5B8DB8"]
d=json.load(open("Step4/experiment_summary.json")); s=d["H1_classification"]; cmp=s["comparisons"]
df=pd.read_csv("Step4/raw_results.csv")
X,y,Xood,dur,durood=A.load_data(); R0,_=A.R0_static(X,dur); R1,c1=A.R1_temporal(X)

fig,ax=plt.subplots(2,2,figsize=(16,12.5),constrained_layout=True)

# A: macro-F1 by representation + CI + significance + refs
a=ax[0,0]
reps=["R0_static","R1_temporal","R2_rocket"]; labs=["R0\nstatic","R1\ntemporal","R2\nROCKET"]
RC=["#9AA0A6","#4AACB0","#E8943A"]
means=[s[r]["f1_mean"] for r in reps]; lo=[s[r]["ci95"][0] for r in reps]; hi=[s[r]["ci95"][1] for r in reps]
err=[[m-l for m,l in zip(means,lo)],[h-m for m,h in zip(means,hi)]]
bars=a.bar(range(3),means,yerr=err,color=RC,capsize=7,width=0.62,edgecolor='black',lw=1.1,error_kw=dict(lw=1.8))
a.axhline(0.25,ls=':',color='#888',lw=1.8); a.text(2.4,0.265,"chance (0.25)",fontsize=13,color='#666',ha='right')
a.axhline(0.679,ls='--',color='#C94F4A',lw=1.8); a.text(2.4,0.692,"firenose static (0.679)",fontsize=13,color='#C94F4A',ha='right')
for i,m in enumerate(means): a.text(i,m+err[1][i]+0.02,f"{m:.3f}",ha='center',fontsize=15,fontweight='bold')
# significance bracket R0 vs R1
def star(p): return "***" if p<1e-3 else ("**" if p<1e-2 else ("*" if p<0.05 else "n.s."))
yb=max(hi)+0.08; a.plot([0,0,1,1],[yb,yb+0.015,yb+0.015,yb],lw=1.6,color='black')
a.text(0.5,yb+0.02,f"{star(cmp['R0_vs_R1']['p'])} (d={cmp['R0_vs_R1']['cohens_d']:.2f})",ha='center',fontsize=15,fontweight='bold')
a.set_xticks(range(3)); a.set_xticklabels(labs); a.set_ylabel("Macro-F1"); a.set_ylim(0,1.0); pl(a,"A")

# B: confusion matrix (R1 temporal, RF, pooled CV predictions)
b=ax[0,1]
Xs=StandardScaler().fit_transform(R1)
rf=RandomForestClassifier(n_estimators=300,class_weight="balanced",random_state=0,n_jobs=-1)
yp=cross_val_predict(rf,Xs,y,cv=StratifiedKFold(4,shuffle=True,random_state=0))
cm=confusion_matrix(y,yp); cmn=cm/cm.sum(1,keepdims=True)
im=b.imshow(cmn,cmap="Oranges",vmin=0,vmax=1,aspect="auto")
for i in range(4):
    for j in range(4):
        b.text(j,i,f"{cmn[i,j]:.2f}",ha='center',va='center',fontsize=15,
               color='white' if cmn[i,j]>0.55 else '#222',fontweight='bold' if i==j else 'normal')
b.set_xticks(range(4)); b.set_yticks(range(4)); b.set_xticklabels(NAMES,rotation=30,ha='right'); b.set_yticklabels(NAMES)
b.set_xlabel("Predicted"); b.set_ylabel("True"); b.set_title("R1 temporal (RF)",fontsize=17)
cb=fig.colorbar(im,ax=b,fraction=0.046,pad=0.04); cb.set_label("Recall",fontsize=14)
pl(b,"B")

# C: per-class F1 (R0 static vs R1 temporal), grouped bars
c=ax[1,0]
def perclass_f1(M):
    Ms=StandardScaler().fit_transform(M)
    rf_=RandomForestClassifier(n_estimators=300,class_weight="balanced",random_state=0,n_jobs=-1)
    yp_=cross_val_predict(rf_,Ms,y,cv=StratifiedKFold(4,shuffle=True,random_state=0))
    from sklearn.metrics import f1_score as _f1
    return _f1(y,yp_,average=None)
f0=perclass_f1(R0); f1c=perclass_f1(R1)
xk=np.arange(4); w=0.38
c.bar(xk-w/2,f0,w,label="R0 static",color="#9AA0A6",edgecolor='black',lw=1.0)
c.bar(xk+w/2,f1c,w,label="R1 temporal",color="#4AACB0",edgecolor='black',lw=1.0)
for i in range(4):
    d_=f1c[i]-f0[i]; c.text(xk[i]+w/2,f1c[i]+0.015,("+%.2f"%d_) if d_>=0 else ("%.2f"%d_),
        ha='center',fontsize=13,color=("#2E7D6B" if d_>=0 else "#C94F4A"),fontweight='bold')
c.set_xticks(xk); c.set_xticklabels(NAMES,fontsize=15); c.set_ylabel("Per-class F1")
c.set_ylim(0,1.0); c.legend(frameon=False,loc='upper right',ncol=1)
c.set_title("Where dynamics helps (per class)",fontsize=16); pl(c,"C")

# D: top temporal feature importances (R1, RF full fit)
dd=ax[1,1]
rf2=RandomForestClassifier(n_estimators=400,class_weight="balanced",random_state=0,n_jobs=-1).fit(Xs,y)
imp=rf2.feature_importances_; idx=np.argsort(imp)[::-1][:10][::-1]
dd.barh(range(len(idx)),imp[idx],color="#4AACB0",edgecolor='black',lw=0.9)
dd.set_yticks(range(len(idx))); dd.set_yticklabels([c1[i] for i in idx],fontsize=14)
dd.set_xlabel("RF feature importance"); dd.set_title("Top temporal features",fontsize=16); pl(dd,"D")

fig.savefig("figure/Fig3_Classification.png",dpi=300,bbox_inches='tight',facecolor='white')
print("saved Fig2; CM diag recall:",np.round(np.diag(cmn),2),"top feat:",c1[idx[-1]])
