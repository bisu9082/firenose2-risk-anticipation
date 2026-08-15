import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.gridspec as gridspec
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,
 'axes.labelsize':19,'xtick.labelsize':14,'ytick.labelsize':14,'legend.fontsize':13,'savefig.dpi':300})
GAS={'CO':'#555555','HCN':'#7B5EA7','HCl':'#2E8B8B','Acrolein':'#8A8F3C','HF':'#B05070','NO2':'#C97B2E'}
def pl(ax,t,x=-0.02): ax.text(x,1.10,t,transform=ax.transAxes,fontsize=27,fontweight='bold',ha='left',va='top')

fig=plt.figure(figsize=(19,16.2))
gs=gridspec.GridSpec(2,3,figure=fig,height_ratios=[1.545,1.0],hspace=0.08,wspace=0.44,
                     left=0.035,right=0.98,top=0.945,bottom=0.06)
# ================= (a) scenario -> material -> gas flow =================
a=fig.add_subplot(gs[0,:]); a.set_xlim(0,10); a.set_ylim(2.3,9.7); a.axis('off')
pass  # A label drawn later, aligned with B
import os
if os.path.exists("figure/fig1a_custom_crop.png"):
    _img=plt.imread("figure/fig1a_custom_crop.png")
    a.set_xlim(0,10); a.set_ylim(0,10)
    a.imshow(_img,extent=[0,10,0,10],aspect='auto',zorder=10)
scen=[("Restaurant / kitchen",["Cooking oil","Wood furniture","PVC flooring"],
       [("Acrolein",1),("CO",1),("HCl",0.6) ],1.52),
      ("Retail / office",["Textiles & PUR furniture","MDF boards"],
       [("HCN",1),("CO",0.8),("Acrolein",0.5)],3.97),
      ("Industrial facility",["PVC cable trays","PIR/PUR insulation","Polymer feedstock"],
       [("HCl",1),("HCN",1),("CO",0.8)],6.42),
      ("EV / energy storage",["Li-ion battery packs"],
       [("HF",1),("CO",0.6)],8.72)]
for name,mats,gases,xc in scen:
    a.add_patch(FancyBboxPatch((xc-1.02,6.4),2.04,2.9,boxstyle="round,pad=0.12",
                fc="#F5EFE7",ec="#8B7355",lw=1.6))
    a.text(xc,8.85,name,ha='center',fontsize=14.5,fontweight='bold',color="#4A3A28")
    for j,mtxt in enumerate(mats):
        a.text(xc,8.25-j*0.52,mtxt,ha='center',fontsize=12,color="#333")
    # gas chips below
    n=len(gases); w=0.86
    for j,(g,rel) in enumerate(gases):
        gx=xc+(j-(n-1)/2)*w
        a.add_patch(FancyArrowPatch((xc,6.35),(gx,5.15),arrowstyle="-|>",lw=1.6+1.4*rel,
                    color=GAS[g],alpha=0.5+0.4*rel,mutation_scale=16))
        a.add_patch(FancyBboxPatch((gx-0.38,4.45),0.76,0.62,boxstyle="round,pad=0.06",
                    fc='white',ec=GAS[g],lw=2.0))
        a.text(gx,4.76,g,ha='center',va='center',fontsize=11.5,fontweight='bold',color=GAS[g])
a.text(8.72,4.08,"HF 20–200 · POF$_3$ 15–22 mg/Wh",ha='center',fontsize=10.5,color='#B05070',fontweight='bold')
a.add_patch(FancyBboxPatch((0.3,2.5),9.6,1.15,boxstyle="round,pad=0.1",fc="#FBF7F0",ec="#C94F4A",lw=1.6))
a.text(5,3.35,"Each material class emits a DIFFERENT toxic-gas spectrum, at different rates and lethality",
       ha='center',fontsize=14.5,fontweight='bold',color="#8A3A34")
a.text(5,2.85,"→ identifying WHAT is burning, EARLY, enables species-informed hazard response  (this study)",
       ha='center',fontsize=13.5,color="#555")

# ================= (b) gas toxic potency lollipop (log ppm) =================
b=fig.add_subplot(gs[1,0])
_bb=b.get_position(); _lx=_bb.x0-0.13*_bb.width
_ab=a.get_position()
fig.text(_lx,_ab.y1+0.004,"A",fontsize=27,fontweight='bold',ha='left',va='bottom')
fig.text(_lx,_bb.y1+0.012,"B",fontsize=27,fontweight='bold',ha='left',va='bottom')
gases=[("Acrolein",30,150),("SO$_2$",150,1400),("HCN",None,165),("NO$_2$",170,250),
       ("Formaldehyde",250,750),("HF",500,2900),("HCl",1000,3800),("CO",None,5700)]
cols=['#8A8F3C','#999','#7B5EA7','#C97B2E','#999','#B05070','#2E8B8B','#555555']
yk=np.arange(len(gases))
for i,((g,ic,lc),c) in enumerate(zip(gases,cols)):
    b.plot([lc],[i],'o',ms=13,color=c,mec='black',zorder=5)
    if ic:
        b.plot([ic],[i],'s',ms=10,color=c,mec='black',alpha=0.65,zorder=5)
        b.plot([ic,lc],[i,i],'-',color=c,lw=2.2,alpha=0.6)
b.set_xscale('log'); b.set_yticks(yk); b.set_yticklabels([g for g,_,_ in gases],fontsize=13)
b.set_xlabel("Concentration (ppm, 30-min)")
from matplotlib.lines import Line2D
b.legend(handles=[Line2D([0],[0],marker='s',ls='',color='#777',mec='black',label='IC$_{50}$',ms=9),
                  Line2D([0],[0],marker='o',ls='',color='#777',mec='black',label='LC$_{50}$',ms=10)],
         frameon=False,loc='lower left')
b.set_title("Toxic potency of fire gases",fontsize=15); b.invert_yaxis()

# ================= (c) material LC50 heat-strip + HF box =================
c=fig.add_subplot(gs[1,1]); pl(c,"C",x=-0.16)
mats=["Glass wool","Stone wool","Phenolic foam","EPS","PUR","PIR"]
conds=["Smould.","Well-vent.","Under-vent.\n(φ~1.2)","Under-vent.\n(φ~1.9)"]
M=np.array([[163.6,np.nan,np.nan,np.nan],[388.1,np.nan,np.nan,np.nan],
            [186.3,43.3,22.3,21.0],[5648.5,28.4,27.9,27.6],
            [337.2,15.7,10.3,11.4],[498.4,16.5,10.7,8.3]])
logM=np.log10(M)
im=c.imshow(logM,cmap="YlOrRd_r",aspect="auto",vmin=0.8,vmax=3.0)
for i in range(len(mats)):
    for j in range(4):
        if np.isfinite(M[i,j]):
            c.text(j,i,f"{M[i,j]:.0f}" if M[i,j]<1000 else f"{M[i,j]:.0f}",ha='center',va='center',
                   fontsize=11.5,fontweight='bold' if M[i,j]<15 else 'normal',
                   color='white' if logM[i,j]<1.45 else '#333')
        else:
            c.text(j,i,"—",ha='center',va='center',color='#bbb')
c.set_xticks(range(4)); c.set_xticklabels(conds,fontsize=11.5)
c.set_yticks(range(len(mats))); c.set_yticklabels(mats,fontsize=12.5)
cb=fig.colorbar(im,ax=c,fraction=0.034,pad=0.02)
cb.ax.invert_yaxis(); cb.ax.tick_params(labelsize=10)
cb.ax.set_title("log$_{10}$\nLC$_{50}$",fontsize=10,pad=6)
c.set_title("Material lethality, LC$_{50}$ g m$^{-3}$ (lower = worse)",fontsize=14.5)


# ================= (d) HCN potential: N content =================
d=fig.add_subplot(gs[1,2]); pl(d,"D",x=-0.15)
items=[("MDF",3.69),("PIR foam",6.15),("MDF-FR",6.73),("PU foam (CMHR)",8.22),
       ("Polyamide 6",12.4),("Blended fabric\n(acrylic/wool/PET)",16.7)]
yv=np.arange(len(items)); vals=[v for _,v in items]
bars=d.barh(yv,vals,color='#7B5EA7',edgecolor='black',lw=1.0,alpha=0.85,height=0.62)
for i,v in enumerate(vals): d.text(v+0.25,i,f"{v}%",va='center',fontsize=12,fontweight='bold',color='#5B4382')
d.set_yticks(yv); d.set_yticklabels([n for n,_ in items],fontsize=12)
d.set_xlabel("Fuel nitrogen content (wt%)"); d.set_xlim(0,20)
d.set_title("HCN potential scales with fuel N",fontsize=15)
d.invert_yaxis()
d.text(0.975,0.975,"PVC:\ntheoretical\nHCl yield\n0.585 g/g\n(most Cl\nreleased as HCl)",transform=d.transAxes,
       ha='right',va='top',fontsize=11,color='#2E8B8B',fontweight='bold',linespacing=1.25,
       bbox=dict(boxstyle="round,pad=0.4",fc='white',ec='#2E8B8B',lw=1.6))

fig.savefig("figure/Fig1_HazardLandscape.png",dpi=300,bbox_inches='tight',facecolor='white')
print("saved Fig1_HazardLandscape.png")
