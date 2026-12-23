"""External stepped ramps. Each acquisition is a plateau, not a known instant."""
from figures import plt,save,ink,blue,amber,label,green,faint,keys,ext,write,read,OUT,np
def rows(tag,i,threshold=1):
    return [r for r in ext if r['tag']==tag and int(r['observation_id'])==i and float(r['threshold_pct'])==threshold]
def summary():
    combined=[]
    for i in sorted({int(r['observation_id']) for r in ext}):
        q=[r for r in ext if int(r['observation_id'])==i and float(r['threshold_pct'])==1]
        if len(q)!=3:continue
        r=q[0]
        out={k:r[k] for k in ['study','observation_id','observed','temperature_K','lo_s','hi_s','criterion']}
        out.update({f"end_{s['seed']}":s['model_end'] for s in q})
        out.update({k:sum(int(t[k]) for t in q) for k in ['phase_any','phase_throughout','compatible','robust']})
        combined.append(out)
    write('external_by_observation.csv',combined)
def plot():
    f,(a,b)=plt.subplots(1,2,figsize=(12.75,4.6),gridspec_kw={'width_ratios':[1,1.5]})
    f.subplots_adjust(left=.108,right=.991,bottom=.23,top=.73,wspace=.26)
    f.text(.02,.955,'GST-225  ·  Stepped heating',fontsize=18,weight='bold')
    a.set_title('First cubic-positive hold',loc='left',pad=14)
    names=['Li  ·  chip 2','Li  ·  chip 3','Luong']
    for y,(tag,i) in enumerate([('li2',50),('li3',51),('luong',58)]):
        q=rows(tag,i)
        assert len(q)==3 and len({r['model_first_B_hold_K'] for r in q})==1
        T=float(q[0]['temperature_K']);K=float(q[0]['model_first_B_hold_K'])
        a.plot([K,T],[y,y],lw=2.1,c='#9BAFBD')
        a.scatter(T,y,marker='D',s=77,color=ink,zorder=4)
        a.scatter(K,y,marker='o',s=95,color=blue,zorder=4)
        a.text(.5*(T+K),y-.115,f'{K-T:+.0f} K'.replace('-','−'),ha='center',fontsize=11,color=blue,weight='bold')
    a.set_xlim(389,427);a.set_ylim(2.5,-.5);a.set_yticks([0,1,2],names);a.set_xticks([393.15,403.15,413.15,423.15],[393,403,413,423])
    a.grid(axis='x',color=faint);a.set_xlabel('Hold temperature (K)')
    f.legend(handles=keys([('D',ink,'Experiment'),('o',blue,'Model at 1%')]),ncol=2,handletextpad=.25,
             columnspacing=1.1,loc='upper left',bbox_to_anchor=(.43,1.039),fontsize=12)
    b.set_title('Luong  ·  Phase during each hold',loc='left',pad=14)
    cases=[rows('luong',i) for i in range(57,66)]
    assert all(len(q)==3 for q in cases)
    colors={'A':'#60747F','A+B':'#785AA1','B':blue,'B+C':'#00877D','C':amber,'A+B+C':'#77876C'}
    def label_cell(x,y,short):
        from matplotlib.patches import Rectangle
        b.add_patch(Rectangle((x-.476,y-.426),.952,.852,fc=colors[short],ec='none'))
        b.text(x,y,short,ha='center',va='center',color='white',weight='bold',size=11)
    for j,q in enumerate(cases):
        obs=q[0]['observed'].replace('amorphous','A').replace('cubic','B').replace('trigonal','C').replace(' ','')
        label_cell(j,0,obs)
        for k,r in enumerate(q):
            label_cell(j,k+1,r['model_end'])
    b.set_xlim(-.5,8.5);b.set_ylim(3.5,-.5)
    b.set_yticks([0,1,2,3],['Reported','Seed 704','Seed 705','Seed 706'],fontsize=11)
    b.set_xticks(range(9),[f"{float(q[0]['temperature_K']):.0f}" for q in cases],fontsize=11)
    b.set_xlabel('Hold temperature (K)')
    b.spines['bottom'].set_visible(False)
    f.text(.02,.025,'A  Amorphous      B  Cubic      C  Trigonal',size=11,color=label)
    f.text(.475,.025,'Model cells show the end of each hold. A + sign denotes coexistence.',size=11,color=label)
    save(f,'stepped')
if __name__=='__main__':
    summary()
    if len(rows('luong',65))==3:plot()
