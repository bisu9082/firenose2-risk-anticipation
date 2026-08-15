#!/usr/bin/env python3
"""Fig4 (redesigned): Deployable streaming evaluation on a fixed-time schedule.
A coverage-lead tradeoff | B window accuracy vs time | C margin distribution |
D evaluation-schedule sensitivity (honest methodological panel)."""
import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','axes.labelsize':22,
 'xtick.labelsize':15,'ytick.labelsize':15,'legend.fontsize':15,'savefig.dpi':300})
DYN="#2E8B8B"; STA="#888888"; ACC="#C94F4A"; OK="#2E7D46"
cv=json.load(open("Step4/fixed_grid_curve.json"))
z=np.load("Step4/fg_fig_arrays.npz")
TG,nw,haz,t_call,acc_d,acc_s=z["TG"],z["nw"],z["haz"],z["t_call"],z["acc_d"],z["acc_s"]
fig,axs=plt.subplots(2,2,figsize=(20,11))
plt.subplots_adjust(hspace=0.42,wspace=0.25,left=0.06,right=0.98,top=0.92,bottom=0.08)
a,b,c,d=axs.flat
for ax in axs.flat:
    for sp in ("top","right"): ax.spines[sp].set_visible(False)

# A — coverage-lead tradeoff
for key,col,mk,lb in (("dynamic",DYN,"o","Temporal (R1)"),("static",STA,"s","Static (R0)")):
    r=cv[key]; cov=[x["call_rate_any"] for x in r]; ld=[x["mean_lead"] for x in r]
    a.plot(cov,ld,mk+"-",color=col,lw=2.5,ms=8,label=lb)
a.axvspan(0.55,0.65,color="#F3E8D8",zorder=0)
a.text(0.60,125,"matched\ncoverage",ha="center",fontsize=13,color="#7A6A50")
a.set_xlabel("Alerted fraction of fires (any call)"); a.set_ylabel("Mean warning lead (s)")
a.set_title("Coverage-lead tradeoff (fixed 60 s schedule)",fontsize=17)
a.legend(loc="upper left",frameon=False)

# B — streaming window accuracy vs time
m=~np.isnan(acc_d)
b.plot(TG[m],acc_d[m],"-",color=DYN,lw=2.5,label="Temporal (R1)")
b.plot(TG[m],acc_s[m],"-",color=STA,lw=2.5,label="Static (R0)")
b.axhline(0.25,color=ACC,ls=":",lw=1.5); b.text(3300,0.265,"chance",color=ACC,fontsize=13,ha="right")
b.set_xlabel("Time since ignition (s)"); b.set_ylabel("Streaming window accuracy")
b.set_title("In-fire accuracy over time",fontsize=17)
b.set_ylim(0.15,0.85); b.legend(loc="upper left",frameon=False)

# C — margin distribution (correct calls before tenability)
ok=(~np.isnan(t_call))&(t_call<haz); marg=(haz-t_call)[ok]
c.hist(marg/60.0,bins=18,color=DYN,alpha=0.85,edgecolor="white")
c.axvline(np.median(marg)/60,color=ACC,lw=2.5,ls="--")
c.text(np.median(marg)/60+1.2,c.get_ylim()[1]*0.9,"median %.0f s"%np.median(marg),color=ACC,fontsize=14)
c.set_xlabel("Margin before tenability (min)"); c.set_ylabel("Fires")
c.set_title("Correct species call before FED = 1 (39% of fires)",fontsize=17)

# D — evaluation schedule sensitivity (honest panel)
labels=["Duration-relative\nschedule\n(not deployable)","Fixed 60 s schedule,\ncoverage-matched\n(deployable)"]
vals=[290,47]; ci=[(114,496),(-46,138)]
bars=d.bar([0,1],vals,width=0.5,color=["#B0B0B0",DYN],edgecolor="white")
for i,(v,(lo,hi)) in enumerate(zip(vals,ci)):
    d.errorbar(i,v,yerr=[[v-lo],[hi-v]],color="#333333",capsize=6,lw=2)
    d.text(i,hi+18,("+%d s (p=0.007)"%v) if i==0 else ("+%d s (n.s., p=0.22)"%v),
           ha="center",fontsize=14,fontweight="bold")
d.axhline(0,color="#333333",lw=1)
d.set_xticks([0,1]); d.set_xticklabels(labels,fontsize=13)
d.set_ylabel("Apparent lead gain,\ntemporal vs static (s)")
d.set_title("Evaluation schedule changes the conclusion",fontsize=17)
d.set_ylim(-80,560)

for ax,lab in zip(axs.flat,"ABCD"):
    p=ax.get_position(); fig.text(p.x0-0.058,p.y1+0.022,lab,fontsize=28,fontweight="bold",ha="left",va="top")
fig.savefig("figure/Fig4_StreamingEvaluation.png",dpi=300,bbox_inches="tight",facecolor="white")
print("saved Fig4_StreamingEvaluation; margin median %.0f s n=%d"%(np.median(marg),ok.sum()))
