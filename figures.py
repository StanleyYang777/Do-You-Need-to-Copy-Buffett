"""Draw the two figures using monthly paired windows and all annual ledger observations."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FuncFormatter,MultipleLocator
from pathlib import Path
import numpy as np
import pandas as pd
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.3,'text.color':'#172530','xtick.color':'#23323C','ytick.color':'#23323C','axes.labelcolor':'#172530','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.linewidth':.6,'axes.edgecolor':'#697985','xtick.major.size':3,'ytick.major.size':0,'svg.fonttype':'none','svg.hashsalt':'BRK'})
navy='#163D5D'; rust='#9D451F'; green='#13736A'
def axis(ax):
 ax.set_axisbelow(True)
 ax.grid(axis='y',color='#DCE1E4',linewidth=.5)
 ax.tick_params(axis='y',pad=4,labelsize=8)
 ax.tick_params(axis='x',pad=4,labelsize=8)
def output(fig,sub,nm):
 for ext in ['png','svg']:
  fig.savefig(sub/(nm+'.'+ext),dpi=420,facecolor='white',metadata={'Date':None} if ext=='svg' else None)
 plt.close(fig)
def make(folder,sub):
 sub.mkdir(exist_ok=True)
 f=pd.read_csv(folder/'fixed_menus.csv').query('menu==12')
 x=np.arange(len(f))
 fig,(a,b)=plt.subplots(2,1,figsize=(6.52,3.50),sharex=True,gridspec_kw={'height_ratios':[1.18,1]})
 fig.subplots_adjust(left=.067,right=.967,top=.90,bottom=.112,hspace=.39)
 for ax in [a,b]:
  axis(ax);ax.set_xlim(0,len(f)-1);ax.axvline(105,color='#6F7880',lw=.75,ls=':')
 a.plot(x,f.median_gap,lw=1.15,color=navy,label='Median of 12 portfolios')
 a.plot(x,f.sp_gap,lw=1.1,color=rust,ls=(0,(4,1.25)),label='S&P 500 total return')
 a.axhline(0,color='#4E5C61',lw=.6)
 a.legend(ncol=2,frameon=False,loc='lower right',bbox_to_anchor=(1,1.01),borderaxespad=0,handlelength=2.5,columnspacing=1.3,fontsize=8)
 a.text(0,1.09,'A   CAGR gap (pp)',transform=a.transAxes,fontweight='bold')
 a.yaxis.set_major_locator(MultipleLocator(4))
 b.step(x,f.match,color=navy,lw=1.1,where='mid',label='Return')
 b.step(x,f.both,color=green,lw=1.15,ls=(0,(2,1)),where='mid',label='Return and drawdown')
 b.legend(ncol=2,frameon=False,loc='lower right',bbox_to_anchor=(1,1.01),borderaxespad=0,handlelength=2.5,columnspacing=1.3,fontsize=8)
 b.text(0,1.09,'B   Portfolios matching BRK.A',transform=b.transAxes,fontweight='bold')
 b.set_ylim(-.32,12.45);b.set_yticks([0,3,6,9,12])
 indices=[0]+[list(f.start).index(str(j)+'-01') for j in [2000,2003,2006,2009,2012,2014,2016]]
 b.set_xticks(indices,[f.start.iloc[i] for i in indices],fontsize=7.85)
 output(fig,sub,'figure_1_decades')
 t=pd.read_csv(folder/'annual_curves.csv'); x=t.fy.values
 fig,(a,b)=plt.subplots(2,1,figsize=(6.52,3.95),sharex=True)
 fig.subplots_adjust(left=.055,right=.97,top=.915,bottom=.097,hspace=.33)
 for ax in [a,b]:
  axis(ax);ax.set_xlim(1965,2025);ax.set_ylim(.57,4.02)
  ax.set_yticks([1,2,3,4],['1×','2×','3×','4×'])
  ax.axvline(1988,color='#77818A',lw=.75,ls=':')
  ax.axhline(1,color='#777F85',lw=.55)
  ax.axhline(3,color='#91969A',ls=(0,(4,3)),lw=.6)
 a.text(0,1.08,'A   Parent and insurance operations',transform=a.transAxes,fontweight='bold')
 b.text(0,1.08,'B   Consolidated group',transform=b.transAxes,fontweight='bold')
 for ax,keys in [(a,[('L1','L1   Market',navy,'-','o'),('L5','L5   Book',rust,(0,(5,1.6)),'s')]),(b,[('L2','L2   Net',navy,'-','o'),('L3','L3   Gross',rust,(0,(5,2)),'^'),('L4','L4   Adjusted liabilities',green,(0,(1,1.6)),'s')])]:
  for k,label,c,ls,m in keys:
   ax.plot(x,t[k],lw=1.15,marker=m,markersize=2.1,markeredgewidth=0,color=c,label=label,ls=ls)
  ax.legend(frameon=False,loc='lower right',bbox_to_anchor=(1,1.002),borderaxespad=0,fontsize=7.9,ncol=3,handlelength=2.2,columnspacing=1.1,handletextpad=.45)
 a.annotate('1974   3.293×',xy=(1974,3.293),xytext=(1977.3,3.49),fontsize=8,arrowprops=dict(arrowstyle='-',lw=.6,color=navy))
 a.text(1988.8,3.54,'FY 1988   First dated report',fontsize=7.9)
 a.annotate('2024   0.881×',xy=(2024,.881),xytext=(2011.4,1.95),fontsize=8,arrowprops=dict(arrowstyle='-',lw=.6,color=navy))
 b.set_xticks(range(1965,2026,5),[str(v) for v in range(1965,2026,5)],fontsize=7.7)
 output(fig,sub,'figure_2_leverage')
if __name__=='__main__':
 root=Path(__file__).parent
 make(root/'results',root/'figures')
