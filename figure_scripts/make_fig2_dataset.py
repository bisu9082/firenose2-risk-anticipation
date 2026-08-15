import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,
 'axes.labelsize':22,'xtick.labelsize':15,'ytick.labelsize':15,'legend.fontsize':15,
 'axes.titlesize':20,'savefig.dpi':300})
S="Step4"; X=np.load(f"{S}/X.npy"); y=np.load(f"{S}/y.npy"); dur=np.load(f"{S}/dur.npy")
L=X.shape[2]; G=np.linspace(0,1,L)
CH={"HRR":0,"CO2":1,"CO":2}
NAMES=["Wood","Polymer","Textile","Composite"]
COL=["#C94F4A","#E8943A","#4AACB0","#5B8DB8"]
def pl(ax,t): ax.text(-0.02,1.18,t,transform=ax.transAxes,fontsize=28,fontweight='bold',ha='left',va='top')

fig,ax=plt.subplots(2,2,figsize=(16,12),constrained_layout=True)

# ---- A: concept schematic (static collapse vs dynamics) ----
a=ax[0,0]
mean_hrr=X[:,0,:].mean(0); mean_hrr=mean_hrr/mean_hrr.max()
a.plot(G,mean_hrr,color="#444444",lw=3,zorder=3)
a.fill_between(G,0,mean_hrr,color="#E8943A",alpha=0.18,zorder=1)
ip=int(np.argmax(mean_hrr))
a.plot(G[ip],mean_hrr[ip],'o',color="#C94F4A",ms=14,zorder=5)
a.vlines(G[ip],0,mean_hrr[ip],color="#C94F4A",ls=":",lw=2)
a.annotate("peak",(G[ip],mean_hrr[ip]),xytext=(G[ip]+0.14,mean_hrr[ip]-0.02),
           fontsize=15,color="#C94F4A",fontweight='bold',
           arrowprops=dict(arrowstyle="-",color="#C94F4A",lw=1.2))
a.text(0.55,0.11,"$\\int$ (area)",fontsize=16,color="#B5701F")
# collapse arrow + boxes
a.annotate("",xy=(0.98,0.55),xytext=(0.72,0.55),xycoords='axes fraction',
           arrowprops=dict(arrowstyle="-|>",lw=2.5,color="#888888"))
a.text(0.995,0.66,"STATIC\nfingerprint\n(2 numbers)",transform=a.transAxes,fontsize=14,
       ha='right',va='center',bbox=dict(boxstyle="round,pad=0.4",fc="#f3e6df",ec="#C94F4A",lw=1.5))
a.text(0.34,0.80,"DYNAMICS\n(full curve kept)",transform=a.transAxes,fontsize=14,ha='left',va='top',
       bbox=dict(boxstyle="round,pad=0.4",fc="#e2eef0",ec="#4AACB0",lw=1.5))
a.set_xlabel("Normalized fire time"); a.set_ylabel("Heat release rate (norm.)")
a.set_ylim(0,1.15); a.set_xlim(0,1); pl(a,"A")

# ---- B: class-mean HRR curves + band ----
b=ax[0,1]
for k in range(4):
    Z=X[y==k,CH["HRR"],:]; m=Z.mean(0); se=Z.std(0)/np.sqrt(Z.shape[0])
    b.plot(G,m,color=COL[k],lw=3,label=NAMES[k])
    b.fill_between(G,np.clip(m-se,0,None),m+se,color=COL[k],alpha=0.18)
b.set_xlabel("Normalized fire time"); b.set_ylabel("Heat release rate (kW)")
b.set_ylim(0,None); b.legend(frameon=False,loc='upper right'); b.set_xlim(0,1); pl(b,"B")

# ---- C: 2D temporal-feature separability (mean HRR vs time-to-peak) ----
c=ax[1,0]
hrr_mean=X[:,CH["HRR"],:].mean(1)
ttp=np.array([G[int(np.argmax(X[i,CH["HRR"],:]))] if X[i,CH["HRR"],:].max()>0 else 0 for i in range(len(y))])
for k in range(4):
    c.scatter(hrr_mean[y==k]+1,ttp[y==k],s=95,color=COL[k],edgecolor='white',lw=0.7,alpha=0.85,label=NAMES[k])
c.set_xscale('log'); c.set_xlabel("Mean heat release rate (kW, log)"); c.set_ylabel("Time-to-peak HRR (frac.)")
c.legend(frameon=False,loc='upper right',ncol=2); c.set_ylim(-0.03,1.05); pl(c,"C")

# ---- D: duration distribution (violin, log) per class ----
d=ax[1,1]
data=[dur[y==k] for k in range(4)]
parts=d.violinplot(data,positions=range(4),showmedians=True,widths=0.8)
for i,pc in enumerate(parts['bodies']):
    pc.set_facecolor(COL[i]); pc.set_edgecolor(COL[i]); pc.set_alpha(0.55)
for key in ('cbars','cmins','cmaxes','cmedians'):
    parts[key].set_color("#333333"); parts[key].set_linewidth(1.6)
for k in range(4):
    d.scatter(np.full((y==k).sum(),k)+np.random.uniform(-0.09,0.09,(y==k).sum()),
              dur[y==k],s=18,color=COL[k],edgecolor='white',lw=0.4,zorder=4)
    d.text(k,dur[y==k].max()*1.15,f"n={int((y==k).sum())}",ha='center',fontsize=14)
d.set_yscale('log'); d.set_xticks(range(4)); d.set_xticklabels(NAMES,fontsize=15)
d.set_ylabel("Fire duration (s, log)"); pl(d,"D")

fig.suptitle("")  # no suptitle (Ku rule)
fig.savefig("figure/Fig2_Dataset.png",dpi=300,bbox_inches='tight',facecolor='white')
print("saved Fig2_Dataset.png", X.shape, "classes", [int((y==k).sum()) for k in range(4)])
