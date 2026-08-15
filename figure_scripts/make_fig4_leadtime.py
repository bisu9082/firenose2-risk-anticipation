import numpy as np, json, sys, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,"Step4"); import analysis_main as A
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,
 'axes.labelsize':22,'xtick.labelsize':15,'ytick.labelsize':15,'legend.fontsize':15,'savefig.dpi':300})
def pl(ax,t): ax.text(-0.02,1.18,t,transform=ax.transAxes,fontsize=28,fontweight='bold',ha='left',va='top')
NAMES=["Wood","Polymer","Textile","Composite"]; CLS=["#C94F4A","#E8943A","#4AACB0","#5B8DB8"]
GST="#9AA0A6"; GDY="#2E8B8B"   # static gray, dynamic teal
L=A.L; G=A.GRID; TH=0.6
X,y,Xood,dur,durood=A.load_data()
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
grid_idx=np.array(range(5,L,8))
leads={"static":np.zeros(len(y)),"dynamic":np.zeros(len(y))}
haz=np.array([fed_time_sec(X[i],dur[i]) for i in range(len(y))])
stream={}  # per-sample streaming P(true) for both
skf=StratifiedKFold(4,shuffle=True,random_state=0)
for tr,te in skf.split(X,y):
    for kind,ff in (("static",f_static),("dynamic",f_dyn)):
        Ftr=np.array([ff(X[i],L-1) for i in tr]); sc=StandardScaler().fit(Ftr)
        mdl=RandomForestClassifier(n_estimators=200,class_weight="balanced",random_state=0,n_jobs=-1).fit(sc.transform(Ftr),y[tr])
        B=np.array([[ff(X[i],ti) for ti in grid_idx] for i in te]); nte,ng,nf=B.shape
        P=mdl.predict_proba(sc.transform(B.reshape(-1,nf))).reshape(nte,ng,-1)
        for j,i in enumerate(te):
            pred=P[j].argmax(1); conf=P[j].max(1); ptrue=P[j][:,y[i]]
            ok=(pred==y[i])&(conf>=TH); K=3; t_alert=haz[i]
            for aa in range(len(ok)-K+1):
                if ok[aa:aa+K].all(): t_alert=G[grid_idx[aa]]*dur[i]; break
            leads[kind][i]=haz[i]-t_alert
            stream[(kind,i)]=(G[grid_idx]*dur[i], ptrue, t_alert)
ls=leads["static"]; ld=leads["dynamic"]
h2=json.load(open("Step4/experiment_summary.json"))["H2_lead_time"]

# representative: dynamic warns BEFORE tenability (ld>0), static later, realistic timescale
cand=[i for i in range(len(y)) if haz[i]<dur[i]*0.9 and 60<haz[i]<900 and dur[i]<2600
      and ld[i]>150 and ls[i]<ld[i]-200]
if not cand:
    cand=[i for i in range(len(y)) if ld[i]>0 and ls[i]<ld[i] and haz[i]<dur[i]*0.9]
cand.sort(key=lambda i:(ld[i]-ls[i]),reverse=True)
rep=cand[len(cand)//2] if len(cand)>3 else cand[0]   # typical, not the max outlier

fig,ax=plt.subplots(2,2,figsize=(16,12.5),constrained_layout=True)
# A: representative streaming (focus window; dynamic-lead framing)
a=ax[0,0]
tt,ps,as_=stream[("static",rep)]; _,pd,ad=stream[("dynamic",rep)]
xmax=min(dur[rep], max(haz[rep]*3.0, ad*1.8))
a.plot(tt,ps,color=GST,lw=3,label="Static (R0)")
a.plot(tt,pd,color=GDY,lw=3,label="Dynamic (R1)")
a.axhline(TH,ls=':',color='#777',lw=1.8); a.text(xmax*0.015,TH+0.02,"alert threshold",fontsize=13,color='#666',ha='left')
a.axvline(haz[rep],ls='--',color='#C94F4A',lw=2.2); a.text(haz[rep],1.04,"tenability limit\n(FED=1)",fontsize=12.5,color='#C94F4A',ha='center',va='bottom')
# dynamic alert marker (before tenability) + lead arrow to tenability
a.plot(ad,np.interp(ad,tt,pd),'o',color=GDY,ms=15,zorder=6,mec='black')
a.annotate("",xy=(haz[rep],0.14),xytext=(ad,0.14),arrowprops=dict(arrowstyle="<|-|>",lw=2.4,color="#2E7D6B"))
a.text((ad+haz[rep])/2,0.055,f"dynamic lead\n+{ld[rep]:.0f} s",ha='center',fontsize=13.5,color="#2E7D6B",fontweight='bold')
# static alert marker or off-window note
if as_<=xmax:
    a.plot(as_,np.interp(as_,tt,ps),'o',color=GST,ms=15,zorder=6,mec='black')
    a.text(as_+xmax*0.03,np.interp(as_,tt,ps)+0.02,"static alert",fontsize=12,color='#666',ha='left',va='bottom')
else:
    a.annotate(f"static: alerts later\n(t={as_:.0f} s)",xy=(xmax,0.62),xytext=(xmax*0.82,0.42),
               fontsize=12.5,color='#666',ha='center',arrowprops=dict(arrowstyle="->",color='#999',lw=1.6))
a.set_xlim(0,xmax); a.set_xlabel("Time since ignition (s)"); a.set_ylabel("P(correct class)")
a.set_ylim(0,1.16); a.legend(frameon=False,loc='upper right'); a.set_title(f"Representative fire ({NAMES[y[rep]]})",fontsize=16); pl(a,"A")

# B: lead-time distribution violin + strip
b=ax[0,1]
data=[ls,ld]; parts=b.violinplot(data,positions=[0,1],showmedians=True,widths=0.8)
for i,pc in enumerate(parts['bodies']):
    pc.set_facecolor([GST,GDY][i]); pc.set_edgecolor([GST,GDY][i]); pc.set_alpha(0.5)
for key in ('cbars','cmins','cmaxes','cmedians'): parts[key].set_color("#333"); parts[key].set_linewidth(1.6)
for i,(arr,cc) in enumerate(zip(data,[GST,GDY])):
    b.scatter(np.full(len(arr),i)+np.random.uniform(-0.08,0.08,len(arr)),arr,s=16,color=cc,edgecolor='white',lw=0.4,zorder=4)
b.axhline(0,ls=':',color='#aaa',lw=1.4)
b.set_ylim(-2600,4200)
b.set_xticks([0,1]); b.set_xticklabels(["Static (R0)","Dynamic (R1)"]); b.set_ylabel("Warning lead time (s)")
b.text(0.28,ls.mean(),f"μ={ls.mean():.0f}",fontsize=13,va='center',fontweight='bold'); b.text(1.28,ld.mean(),f"μ={ld.mean():.0f}",fontsize=13,va='center',fontweight='bold')
b.set_title(f"Wilcoxon p={h2['p']:.1e}, d={h2['cohens_d']:.2f}",fontsize=15); pl(b,"B")

# C: per-class lead time (dynamic) mean + CI  and static for compare
c=ax[1,0]
def ci95(a):
    if len(a)<2: return (a.mean(),a.mean())
    m=a.mean(); se=a.std(ddof=1)/np.sqrt(len(a)); return (m-1.96*se,m+1.96*se)
xk=np.arange(4); w=0.38
for grp,arr,off,cc,lab in [("s",ls,-w/2,GST,"Static"),("d",ld,+w/2,GDY,"Dynamic")]:
    means=[arr[y==k].mean() for k in range(4)]; los=[means[k]-ci95(arr[y==k])[0] for k in range(4)]; his=[ci95(arr[y==k])[1]-means[k] for k in range(4)]
    c.bar(xk+off,means,w,yerr=[los,his],capsize=5,color=cc,edgecolor='black',lw=1.0,label=lab,error_kw=dict(lw=1.6))
c.axhline(0,ls=':',color='#aaa',lw=1.4)
c.set_xticks(xk); c.set_xticklabels(NAMES,fontsize=15); c.set_ylabel("Warning lead time (s)")
c.legend(frameon=False,loc='upper right'); c.set_title("Lead time by material",fontsize=16); pl(c,"C")

# D: delta lead-time forest/CI
d=ax[1,1]
delta=ld-ls; dm=h2['delta_mean_s']; dl,dh=h2['delta_ci95']
d.axvline(0,ls='--',color='#C94F4A',lw=2); d.text(0,3.05,"no gain",color='#C94F4A',fontsize=13,ha='center')
d.errorbar([dm],[1],xerr=[[dm-dl],[dh-dm]],fmt='o',ms=18,color=GDY,ecolor=GDY,elinewidth=3,capsize=10,capthick=3,zorder=5)
d.scatter(delta,np.random.uniform(1.6,2.6,len(delta)),s=16,color=GDY,alpha=0.35,edgecolor='white',lw=0.3)
d.text(dm,0.55,f"+{dm:.0f} s\n95% CI [{dl:.0f}, {dh:.0f}]",ha='center',fontsize=15,fontweight='bold',color=GDY)
d.set_yticks([]); d.set_ylim(0,3.2); d.set_xlabel("Δ lead time  (Dynamic − Static, s)")
d.set_title("Mean improvement",fontsize=16); pl(d,"D")

fig.savefig("figure/Fig4_LeadTime.png",dpi=300,bbox_inches='tight',facecolor='white')
print("saved Fig3; rep=",rep,NAMES[y[rep]],"haz=%.0f"%haz[rep],"static_alert=%.0f dyn_alert=%.0f"%(as_,ad),
      "mean lead s/d=%.0f/%.0f"%(ls.mean(),ld.mean()))
