import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,
 'axes.labelsize':17,'xtick.labelsize':13,'ytick.labelsize':13,'legend.fontsize':12,'savefig.dpi':300})
NAMES=["Wood","Polymer","Textile","Composite"]; CLS=["#C94F4A","#E8943A","#4AACB0","#5B8DB8"]
GAS={'CO':'#555555','HCN':'#7B5EA7','HCl':'#2E8B8B','Acrolein':'#8A8F3C'}
SPECIES={"Wood":["CO","Acrolein"],"Polymer":["CO","HCl","HCN"],"Textile":["HCN","CO"],"Composite":["HCl","HCN","CO"]}
z=np.load("Step4/fg_fig_arrays.npz")   # FIXED 60-s deployable schedule (2026-08-15)
P=z["Pd"]; TG=z["TG"]; nw=z["nw"]; haz=z["haz"]; t_call=z["t_call"]; w=z["w"]; dur=z["dur"]; y=z["y"]
lead_plain=z["lead_plain"]; lead_hz=z["lead_hz"]
called=~np.isnan(t_call); before=called&(t_call<haz)
G=np.linspace(0,1,301); L=301

fig=plt.figure(figsize=(19,12.5))
gs=gridspec.GridSpec(2,3,figure=fig,height_ratios=[1.15,1.0],hspace=0.44,wspace=0.40,
                     left=0.055,right=0.985,top=0.93,bottom=0.075)
def PL(ax,t,x=-0.10,y=1.20): ax.text(x,y,t,transform=ax.transAxes,fontsize=26,fontweight='bold',ha='left',va='top')

# ============ (a) pipeline schematic ============
a=fig.add_subplot(gs[0,0]); a.set_xlim(0,10); a.set_ylim(0,10); a.axis('off')
spine_x=1.05
a.plot([spine_x,spine_x],[1.0,9.3],color="#bbb",lw=2.2,zorder=1)
nodes=[("Streaming gas dynamics","CO, CO$_2$, HRR every few seconds",8.5,"#2E7D6B","MEASURED"),
       ("Temporal ML  →  P(material | t)","sustained-confidence species call",6.2,"#2E7D6B","MEASURED"),
       ("Material → toxic species & lethality","HCN · HCl · acrolein · CO map",3.9,"#7B5EA7","LITERATURE"),
       ("Species-informed hazard forecast","+ hazard-weighted early alert",1.6,"#C94F4A","OUTPUT")]
for title,subtxt,yc,col,tag in nodes:
    a.add_patch(plt.Circle((spine_x,yc),0.34,fc='white',ec=col,lw=2.6,zorder=5))
    a.plot([spine_x],[yc],marker='o',ms=6,color=col,zorder=6)
    a.add_patch(FancyBboxPatch((1.85,yc-0.85),7.5,1.7,boxstyle="round,pad=0.10",
                fc='white',ec="#d8d2c8",lw=1.3,zorder=3))
    a.add_patch(plt.Rectangle((1.85,yc-0.85),0.22,1.7,fc=col,ec='none',zorder=4))
    a.text(2.35,yc+0.30,title,ha='left',va='center',fontsize=12.3,fontweight='bold',color='#333',zorder=5)
    a.text(2.35,yc-0.34,subtxt,ha='left',va='center',fontsize=10.8,color='#777',zorder=5)
    a.text(9.2,yc+0.58,tag,ha='right',fontsize=9,fontweight='bold',color=col,zorder=5)
for y0,y1 in [(8.16,6.54),(5.86,4.24),(3.56,1.94)]:
    a.add_patch(FancyArrowPatch((spine_x,y0),(spine_x,y1),arrowstyle="-|>",mutation_scale=17,lw=2.0,color="#999",zorder=2))

# ============ (b) representative fire: 3-tier timeline ============
# pick representative: called before tenability, margin good, Textile pref
def stability(i):
    tt_=TG[:nw[i]]; m=tt_>=t_call[i]
    return P[i,:nw[i]][m,y[i]].mean() if m.any() else 0
cand=[i for i in range(len(y)) if np.isfinite(t_call[i]) and t_call[i]<haz[i]*0.5
      and 400<haz[i]<2600 and haz[i]<0.85*dur[i] and 0.04*dur[i]<t_call[i] and stability(i)>0.62]
cand.sort(key=lambda i:-stability(i))
rep=cand[0] if cand else int(np.nanargmax(haz-t_call))
tt=TG[:nw[rep]]
sub=gridspec.GridSpecFromSubplotSpec(3,1,subplot_spec=gs[0,1:],hspace=0.16,height_ratios=[1.05,0.40,0.95])
b1=fig.add_subplot(sub[0]); b2=fig.add_subplot(sub[1],sharex=b1); b3=fig.add_subplot(sub[2],sharex=b1)
PL(b1,"B",x=-0.065,y=1.28)
# top: P(class|t) stacked area
b1.stackplot(tt,P[rep,:nw[rep]].T,colors=CLS,labels=NAMES,alpha=0.85)
b1.axvline(t_call[rep],color='black',ls='--',lw=1.8)
b1.set_ylabel("P(material)"); b1.set_ylim(0,1); b1.legend(frameon=False,ncol=4,loc='upper right',fontsize=10.5)
b1.tick_params(labelbottom=False)
b1.set_title(f"Representative fire ({NAMES[y[rep]]}): stream → call → forecast",fontsize=14.5)
# middle: species forecast band
b2.set_ylim(0,1); b2.set_yticks([]); b2.spines['left'].set_visible(False)
b2.axvspan(tt[0],t_call[rep],color='#dddddd',alpha=0.6)
b2.text(max((tt[0]+t_call[rep])/2, 0.02*(tt[-1]-tt[0])),0.5,"uncertain",ha='center',va='center',fontsize=10,color='#777',clip_on=True)
sp=SPECIES[NAMES[y[rep]]]
XMAX=haz[rep]*1.18
b2.axvspan(t_call[rep],XMAX,color=CLS[y[rep]],alpha=0.10)
span=XMAX-tt[0]; cw=0.085*span
for k,g in enumerate(sp):
    xg=t_call[rep]+cw*(0.75+1.15*k)
    b2.add_patch(FancyBboxPatch((xg-cw/2,0.25),cw,0.5,boxstyle="round,pad=0.02",
                 fc='white',ec=GAS[g],lw=2.0,transform=b2.transData))
    b2.text(xg,0.5,g,ha='center',va='center',fontsize=10.5,fontweight='bold',color=GAS[g])
b2.text(t_call[rep]+cw*(0.75+1.15*len(sp)),0.5,"expected species ("+NAMES[y[rep]]+")",
        ha='left',va='center',fontsize=10,color='#666')
b2.set_ylabel("Species\nforecast",fontsize=11)
b2.tick_params(labelbottom=False)
# bottom: FED progression
def fed_series(i):
    X=np.load("Step4/X.npy"); co=X[i,2,:]; dt_min=(dur[i]/(L-1))/60.0
    return np.cumsum(co*1e6/35000.0)*dt_min
fs=fed_series(rep); tsec=G*dur[rep]
b3.plot(tsec,fs,color="#C94F4A",lw=2.6)
b3.axhline(1.0,ls='--',color='#C94F4A',lw=1.6); b3.text(XMAX*0.42,1.07,"FED = 1 (tenability)",ha='left',fontsize=10.5,color='#C94F4A')
b3.axvline(t_call[rep],color='black',ls='--',lw=1.8)
b3.plot(haz[rep],1.0,'o',ms=11,color='#C94F4A',mec='black',zorder=6)
b3.annotate("",xy=(haz[rep],0.55),xytext=(t_call[rep],0.55),arrowprops=dict(arrowstyle="<|-|>",lw=2.2,color="#2E7D6B"))
b3.text(t_call[rep]+(haz[rep]-t_call[rep])*0.5,0.38,f"margin +{haz[rep]-t_call[rep]:.0f} s",ha='center',fontsize=12.5,color="#2E7D6B",fontweight='bold')
b3.text(t_call[rep]+0.012*(tt[-1]-tt[0]),0.92,"species call",ha='left',fontsize=10.5,color='#333',transform=b3.get_xaxis_transform())
b3.set_xlabel("Time since ignition (s)"); b3.set_ylabel("FED (CO)")
b3.set_xlim(0,XMAX); b3.set_ylim(0,1.35)

# ============ (c) call-before-tenability rates ============
c=fig.add_subplot(gs[1,0]); PL(c,"C")
rates=[float((before&(y==k)).sum())/max(int((y==k).sum()),1)*100 for k in range(4)]
ov=float(before.mean())*100; med_marg=float(np.median((haz-t_call)[before]))
bars=c.bar(range(4),rates,color=CLS,edgecolor='black',lw=1.0,width=0.62)
for i,r in enumerate(rates): c.text(i,r+1.5,f"{r:.0f}%",ha='center',fontsize=13,fontweight='bold')
c.axhline(ov,ls='--',color='#555',lw=1.8)
c.text(3.4,ov+2,f"overall {ov:.0f}%",ha='right',fontsize=12,color='#555')
c.set_xticks(range(4)); c.set_xticklabels(NAMES,fontsize=12.5)
c.set_ylabel("Species call before tenability (%)"); c.set_ylim(0,80)
c.set_title(f"Median margin when called: +{med_marg:.0f} s",fontsize=13.5)

# ============ (d) measured vs literature hazard ranking convergence ============
d=fig.add_subplot(gs[1,1]); PL(d,"D")
wn=w/w.max()
order=np.argsort(-wn)
xk=np.arange(4)
d.bar(xk,[wn[i] for i in order],color=[CLS[i] for i in order],edgecolor='black',lw=1.0,width=0.62)
d.set_xticks(xk); d.set_xticklabels([NAMES[i] for i in order],fontsize=12.5)
d.set_ylabel("Measured hazard weight\n(median FED @ 300 s, norm.)")
lit={"Polymer":"lit. LC$_{50}$ 8–16 g m$^{-3}$\n(PUR/PIR: worst)","Textile":"fuel-N 16.7%\n(HCN-rich)",
     "Wood":"CO-dominant","Composite":"cables: HCl"}
for xi,i in enumerate(order):
    d.text(xi,wn[i]+0.045,lit[NAMES[i]],ha='center',fontsize=9.8,color='#555')
d.set_ylim(0,1.32)
d.set_title("Measured ranking mirrors literature toxicity",fontsize=13.5)

# ============ (e) hazard-weighted alert (coverage-matched) ============
e=fig.add_subplot(gs[1,2]); PL(e,"E")
vals=[float(np.nanmedian(lead_plain)),float(np.nanmedian(lead_hz))]
rate_p=float(np.isfinite(lead_plain).mean()); rate_h=float(np.isfinite(lead_hz).mean())
cols=["#9AA0A6","#2E8B8B"]
bars=e.bar([0,1],vals,color=cols,edgecolor='black',lw=1.1,width=0.55)
for i,v in enumerate(vals): e.text(i,v+18,f"{v:.0f} s",ha='center',fontsize=14,fontweight='bold')
e.annotate("",xy=(1,vals[1]+95),xytext=(0,vals[0]+95),arrowprops=dict(arrowstyle="-|>",lw=2.0,color="#2E7D6B"))
e.text(0.5,max(vals)+150,f"+{vals[1]-vals[0]:.0f} s",ha='center',fontsize=14,color="#2E7D6B",fontweight='bold')
e.set_xticks([0,1]); e.set_xticklabels(["Confidence\nalert","Hazard-weighted\nalert"],fontsize=12)
e.set_ylabel("Median warning lead (s)"); e.set_ylim(0,max(vals)+260)
e.set_title(f"Coverage-matched ({rate_p:.0%} vs {rate_h:.0%} alerted)",fontsize=13)

# --- align A label with C-label x and B-label y; match A height to B block ---
_cp=c.get_position(); _clx=_cp.x0-0.10*_cp.width           # C label figure-x
_b1=b1.get_position(); _b3=b3.get_position()
_bly=_b1.y0+1.28*_b1.height                                 # B label figure-y (va=top)
_pa=a.get_position(); _newx0=_clx+0.014
a.set_position([_newx0,_b3.y0,(_pa.x1+0.012)-_newx0,_b1.y1-_b3.y0])
fig.text(_clx,_bly,"A",fontsize=26,fontweight='bold',ha='left',va='top')
fig.savefig("figure/Fig5_HazardAnticipation.png",dpi=300,bbox_inches='tight',facecolor='white')
print("saved Fig5; rep=",rep,NAMES[y[rep]],"call %.0f haz %.0f margin %.0f"%(t_call[rep],haz[rep],haz[rep]-t_call[rep]))
