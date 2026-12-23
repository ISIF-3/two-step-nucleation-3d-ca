"""Render figures from verified seed-level data, without smoothing or imputing missed onsets."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator
from analyze import OUT,V,D,read,write,np
ink='#182F43'; faint='#DDE6EB'; blue='#296298'; amber='#B95926'; green='#007F71'; label='#4E6272';violet='#72529A'
plt.rcParams.update({'font.size':12,'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':'#90A2B0',
    'axes.titleweight':'bold','axes.titlesize':15,'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'xtick.major.size':0,'ytick.major.size':0,
    'axes.axisbelow':True,'legend.frameon':False,'axes.labelpad':8,'savefig.dpi':195})
ramp=read(OUT/'ramp.csv')
ext=read(OUT/'external.csv')
def save(f,name):
    f.savefig(OUT/(name+'.png'),bbox_inches='tight',facecolor='white',pad_inches=.16)
    plt.close(f)
def group(g,p,q=1,clock='frame',rate=None):
    return [r for r in ramp if r['group']==g and r['phase']==p and float(r['threshold_pct'])==q and r['readout']==clock
            and (rate is None or float(r['rate_K_s'])==rate)]
def keys(k):return [Line2D([],[],lw=0,marker=m,mfc=c,mec=c,ms=9,label=l) for m,c,l in k]
rates=[.6,1.1,1.6,2.5]
def kato():
    f,axes=plt.subplots(1,2,figsize=(11.4,4.35))
    f.subplots_adjust(wspace=.22,top=.78,bottom=.19)
    f.text(.085,.963,'Kato  ·  First detection during continuous heating',fontsize=17,weight='bold')
    f.legend(handles=keys([('D',ink,'XRD'),('o',blue,'Cubic'),('o',amber,'Trigonal')]),ncol=3,
             loc='upper right',bbox_to_anchor=(1.008,1.034),handletextpad=.15,columnspacing=.85,fontsize=11)
    for ax,p,c,lim in zip(axes,['cubic','trigonal'],[blue,amber],[(410,456),(500,601)]):
        ax.set_xlim(-.5,3.55);ax.set_ylim(*lim)
        ax.yaxis.set_major_locator(MultipleLocator(10 if p=='cubic' else 20))
        ax.set_xticks(range(4),['0.6','1.1','1.6','2.5'])
        ax.grid(axis='y',color=faint)
        ax.set_xlabel('Heating rate (K/s)')
        ax.set_title(p.capitalize(),pad=8,loc='left',color=c)
        for i,rate in enumerate(rates):
            rows=group('box64',p,rate=rate)
            obs=float(rows[0]['experiment_K'])
            ax.scatter(i-.19,obs,color=ink,marker='D',s=65,zorder=4)
            for j,r in enumerate(rows):
                xx=i+.105+j*.112
                if r['detected']=='0':
                    ax.text(xx,593,'ND',size=10,color=c,weight='bold',ha='center')
                else:ax.scatter(xx,float(r['model_K']),color=c,s=62,edgecolor='white',linewidth=.85,zorder=4)
    axes[0].set_ylabel('Temperature (K)')
    f.text(.085,-.005,'Each circle is one 64³ run at the 1% threshold.    ND = below 1% through 600 K.',color=label,fontsize=11)
    save(f,'kato')
def numerical():
    f,axes=plt.subplots(1,3,figsize=(12.6,4.15),gridspec_kw={'width_ratios':[.96,1.22,1]})
    f.subplots_adjust(left=.07,right=.99,top=.75,wspace=.40,bottom=.20)
    f.text(.03,.963,'Sensitivity of the GST-225 predictions',weight='bold',fontsize=17)
    ax=axes[0];ax.set_title('Trigonal by 600 K',loc='left',pad=11)
    for j,n in enumerate([32,48,64]):
        z=group(f'box{n}','trigonal');num=sum(int(r['detected']) for r in z)
        ax.bar(j,12,color='#EDF1F4',width=.69);ax.bar(j,num,color=amber,width=.69)
        ax.text(j,num-.45,f'{num}/12',ha='center',va='top',color='white',weight='bold',fontsize=12)
    ax.set_xticks(range(3),['32³','48³','64³']);ax.set_yticks([0,3,6,9,12]);ax.set_ylim(0,12.1)
    ax.set_xlabel('Box size (voxels)');ax.set_ylabel('Runs');ax.grid(axis='y',color=faint)
    ax=axes[1];ax.set_title('Trigonal at 2.5 K/s',loc='left',pad=11);ax.set_ylabel('Temperature (K)')
    ax.set_ylim(520,605);ax.set_xlim(-.55,2.55);ax.grid(axis='y',color=faint)
    ax.axhline(575.15,color=ink,lw=1.5,ls='--');ax.text(-.5,576.7,'XRD',backgroundcolor='white',fontsize=10)
    for i,g in enumerate(['box64','fine','fresh']):
        rows=group(g,'trigonal',rate=2.5)
        for j,r in enumerate(rows):
            if r['detected']=='0':ax.text(i,593,'ND',ha='center',weight='bold',color=amber,fontsize=11)
            else:ax.scatter(i+(j-.5)*.18,float(r['model_K']),color=amber,s=68,edgecolor='white',linewidth=.8,zorder=4)
    ax.set_xticks(range(3),['1 K\n701–703','0.5 K\n701–703','1 K\n704–706'],fontsize=11)
    ax.set_xlabel('Temperature step and seeds')
    ax=axes[2];ax.set_title('Cubic onset error',loc='left',pad=11);ax.grid(axis='y',color=faint)
    for i,q in enumerate([.1,1,5]):
        z=group('box64','cubic',q);mae=np.mean([abs(float(r['error_K'])) for r in z])
        ax.bar(i,mae,color=blue,width=.64)
        ax.text(i,mae+.4,f'{mae:.1f}',ha='center',color=blue,weight='bold')
    ax.set_xticks(range(3),['0.1%','1%','5%']);ax.set_ylim(0,18);ax.set_yticks([0,4,8,12,16])
    ax.set_xlabel('Detection threshold');ax.set_ylabel('Mean absolute error (K)')
    save(f,'sensitivity')
def legacy():
    z=read(V/'sources/earlier_onsets.csv')
    out=[]
    for r in z:
        if float(r['alpha_A'])!=5e-6:continue
        for item in group('box64',r['phase'],rate=float(r['rate_K_s'])):
            T=float(r['seed'+item['seed']+'_K']);ref=float(r['Kato_XRD_K'])
            assert ref==float(item['experiment_K'])
            out.append(dict(rate_K_s=r['rate_K_s'],phase=r['phase'],seed=item['seed'],experiment_K=ref,
                      earlier_K=T,earlier_error_K=round(T-ref,6),spatial_K=item['model_K'],spatial_error_K=item['error_K']))
    assert len(out)==24
    write('earlier_vs_spatial.csv',out)
if __name__=='__main__':
    kato();numerical();legacy()
