#!/usr/bin/env python3
import numpy as np, json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','axes.labelsize':17,'xtick.labelsize':13,
 'ytick.labelsize':13,'legend.fontsize':13,'savefig.dpi':300,
 'axes.spines.top':False,'axes.spines.right':False})
NAMES=["Wood","Polymer","Textile","Composite"]; CLS=["#C94F4A","#E8943A","#4AACB0","#5B8DB8"]
DYN="#2E8B8B"; STA="#888888"
E=json.load(open("Step4/experiment_summary.json")); S=json.load(open("Step4/si_extras.json"))

# ── S1: OOD (LOCO AUROC static vs dynamic + wildland) ──
fig,ax=plt.subplots(figsize=(10,6))
st=E["H3_ood"]["static_R0"]; dy=E["H3_ood"]["dynamic_recon"]
cats=NAMES+["wildland"]
xs=np.arange(len(cats)); wdt=0.36
ax.bar(xs-wdt/2,[st[c] for c in cats],wdt,color=STA,label="Static (IsolationForest)")
ax.bar(xs+wdt/2,[dy[c] for c in cats],wdt,color=DYN,label="Dynamic (PCA reconstruction)")
ax.axhline(0.5,ls=":",color="#C94F4A",lw=1.5); ax.text(4.35,0.512,"chance",color="#C94F4A",fontsize=12,ha="right")
ax.set_xticks(xs); ax.set_xticklabels(cats)
ax.set_ylabel("OOD detection AUROC"); ax.set_ylim(0,1.0)
ax.legend(frameon=False,loc="upper right")
ax.set_title("Leave-one-class-out and wildland OOD: dynamics do not help",fontsize=14)
fig.tight_layout(); fig.savefig("figure/FigS1_OOD.png",dpi=300,facecolor="white"); plt.close(fig)

# ── S4: smoke availability ──
fig,ax=plt.subplots(figsize=(9,5.5))
sm=S["smoke_availability"]
vals=[sm[n]["available"]/sm[n]["n"]*100 for n in NAMES]
ax.bar(range(4),vals,color=CLS,edgecolor="black",width=0.6)
for i,v in enumerate(vals): ax.text(i,v+1.5,f"{v:.0f}%",ha="center",fontsize=13,fontweight="bold")
ax.set_xticks(range(4)); ax.set_xticklabels(NAMES)
ax.set_ylabel("Records with smoke channel (%)"); ax.set_ylim(0,112)
ax.set_title("Smoke-channel availability by class (overall 86%)",fontsize=14)
fig.tight_layout(); fig.savefig("figure/FigS4_SmokeAvailability.png",dpi=300,facecolor="white"); plt.close(fig)

# ── S5: hazard-weighted threshold sweep ──
fig,ax=plt.subplots(figsize=(10,6))
sw=S["hz_threshold_sweep"]
th=[r["theta"] for r in sw]; rate=[r["alert_rate"] for r in sw]; lead=[r["median_lead_s"] for r in sw]
ax.plot(th,lead,"o-",color=DYN,lw=2.5,ms=8)
ax.set_xlabel(r"Hazard-score threshold $\theta_{hz}$"); ax.set_ylabel("Median warning lead (s)",color=DYN)
ax.tick_params(axis="y",labelcolor=DYN)
ax2=ax.twinx(); ax2.spines['top'].set_visible(False)
ax2.plot(th,rate,"s--",color="#B0793A",lw=2,ms=7)
ax2.set_ylabel("Alerted fraction",color="#B0793A"); ax2.tick_params(axis="y",labelcolor="#B0793A")
ax2.set_ylim(0,1.1)
ax.axvline(0.79,ls=":",color="#555",lw=1.5)
ax.text(0.79,ax.get_ylim()[0]+60," coverage-matched (0.79)",fontsize=12,color="#555")
ax.set_title("Hazard-weighted alert: threshold sensitivity",fontsize=14)
fig.tight_layout(); fig.savefig("figure/FigS5_ThresholdSweep.png",dpi=300,facecolor="white"); plt.close(fig)
print("saved S1/S4/S5")
