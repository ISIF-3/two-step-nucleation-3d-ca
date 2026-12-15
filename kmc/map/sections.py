"""Native-time views of three histories and mean cubic retention windows."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

def sections(stats, out):
    ca,kmc='#B65621','#203888'
    fig,axs=plt.subplots(1,3,figsize=(12,3.7))
    fig.subplots_adjust(top=.77,bottom=.18,left=.065,right=.982,wspace=.15)
    panels=[('isothermal',300,'300 K  ·  Isothermal',3600,[0,6,12,18,24],'Hold time (h)'),
            ('isothermal',400,'400 K  ·  Isothermal',3600,[0,6,12,18,24],'Hold time (h)'),
            ('ramp_hold',525,'525 K  ·  Ramp + hold',1,[1,3,10,30,100,300],'Hold time (s)')]
    for i,(p,t,title,div,ticks,label) in enumerate(panels):
        ax=axs[i]
        rows=stats.xs((p,t),level=('protocol','target_K')).sort_index()
        if not (rows.KMC_n==8).all():
            raise ValueError(f'Incomplete seed set for {t} K')
        x=rows.index.to_numpy()/div
        for k,col,marker in [('CA',ca,'o'),('KMC',kmc,'s')]:
            ax.plot(x,rows[k+'_mean_pct'],color=col,linewidth=2,marker=marker,ms=4.8 if k=='CA' else 3.3,
                    markerfacecolor='white' if k=='CA' else kmc,markeredgewidth=1.25,clip_on=True)
        ax.set_title(title,fontsize=13,color='#172933',pad=9,weight='semibold')
        if i==2:ax.set_xscale('log')
        ax.set(xlim=(ticks[0],ticks[-1]),ylim=(-3,103),xlabel=label,yticks=[0,25,50,75,100])
        ax.set_xticks(ticks,labels=[str(q) for q in ticks])
        ax.minorticks_off()
        ax.set_axisbelow(True); ax.grid(axis='y',color='#E2E9ED')
        ax.spines[['top','right']].set_visible(False)
        ax.spines[['left','bottom']].set_color('#728894')
        ax.tick_params(colors='#344B58')
        if not i:ax.set_ylabel('Mean cubic fraction (%)')
        else:ax.tick_params(labelleft=False)
    fig.legend(axs[0].get_lines(),['Time-stepped CA','Interface KMC'],loc='upper center',
               frameon=False,ncol=2,fontsize=11,bbox_to_anchor=(.515,1.004))
    fig.savefig(Path(out)/'gst225_kmc_ca_sections.png',dpi=195,facecolor='white',bbox_inches='tight')
    plt.close(fig)


def grid_windows(stats, path):
    """Contiguous sampled holds with mean cubic fraction >=90%. No inferred crossing times."""
    rows=[]
    for (p,t),v in stats.groupby(level=['protocol','target_K']):
        d=v.droplevel(['protocol','target_K']).sort_index()
        holds=d.index.to_numpy()
        for m in ['CA','KMC']:
            if not (d[m+'_n']==8).all():
                raise ValueError(f'Incomplete series at {p} {t} K')
            passed=d[m+'_mean_pct'].to_numpy()>=90
            starts=np.flatnonzero(passed & ~np.r_[False,passed[:-1]])
            ends=np.flatnonzero(passed & ~np.r_[passed[1:],False])
            if not len(starts):rows.append((p,t,m,0,None,None,None,None))
            for i,(a,b) in enumerate(zip(starts,ends,strict=True),1):
                rows.append((p,t,m,i,holds[a-1] if a else None,holds[a],holds[b],
                             holds[b+1] if b+1<len(d) else None))
    pd.DataFrame(rows,columns=['protocol','target_K','method','interval','previous_below_s',
        'first_observed_ge90_s','last_observed_ge90_s','next_below_s']).to_csv(path,index=False)


def seed_composition(ca_trials, kmc_trials, out):
    """Stack all three phase fractions within each seed. Do not sort by outcome."""
    from matplotlib.patches import Patch
    panels=[('isothermal',300,42172.65034286,'300 K   ·   11.71 h','Isothermal'),
            ('ramp_hold',400,10**(33/8),'400 K   ·   3.70 h','Ramp + hold'),
            ('ramp_hold',425,86400.,'425 K   ·   24 h','Ramp + hold')]
    colors=['#C9D5DF','#203888','#E19C66']
    fig,ax=plt.subplots(2,3,figsize=(11.5,5.6),sharex=True,sharey=True)
    fig.subplots_adjust(top=.795,bottom=.13,left=.093,right=.985,wspace=.18,hspace=.35)
    for i,(source,method) in enumerate([(ca_trials,'CA'), (kmc_trials,'KMC')]):
        frame=pd.read_csv(source) if not isinstance(source,pd.DataFrame) else source
        for j,(protocol,t,h,title,name) in enumerate(panels):
            sub=frame[(frame.protocol==protocol)&(frame.target_K==t)&
                      (np.abs(frame.hold_s-h)<1e-7)].sort_values('seed')
            assert list(sub.seed)==list(range(701,709))
            a=ax[i,j]
            btm=np.zeros(len(sub))
            for k,color in zip('ABC',colors,strict=True):
                y=100*sub['X_'+k].values
                a.bar(sub.seed,y,bottom=btm,width=.79,color=color,edgecolor='none')
                btm+=y
            np.testing.assert_allclose(btm,100.,atol=1e-7,rtol=0.)
            if not i:
                a.text(.5,1.24,title,transform=a.transAxes,ha='center',fontsize=13,
                       color='#192D3C',weight='semibold')
                a.text(.5,1.11,name,transform=a.transAxes,ha='center',fontsize=11,color='#344B58')
            a.text(.5,-.21 if not i else -.36,f'Mean cubic   {100*sub.X_B.mean():.1f}%',
                   transform=a.transAxes,ha='center',fontsize=11,color=colors[1],weight='medium')
            if not j:a.set_ylabel(method+'\nPhase fraction (%)',labelpad=6,fontsize=11)
            a.set(xticks=range(701,709),yticks=[0,25,50,75,100],xlim=(700.4,708.6),ylim=(0,100))
            a.tick_params(labelsize=9,colors='#334957',length=2)
            a.spines[['top','right']].set_visible(False)
            a.spines[['left','bottom']].set_color('#8EA0AD')
    fig.legend([Patch(facecolor=c) for c in colors],['Amorphous','Cubic','Trigonal'],
               ncol=3,frameon=False,loc='upper center',bbox_to_anchor=(.54,1.025),fontsize=11)
    fig.text(.54,-.025,'Seed',ha='center',fontsize=11)
    fig.savefig(Path(out)/'gst225_kmc_ca_seed_composition.png',dpi=195,bbox_inches='tight',facecolor='white')
    plt.close(fig)
