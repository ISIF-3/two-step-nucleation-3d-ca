"""Same final temperature and dwell, different prior states. This panel compares simulations only."""
from figures import V,OUT,plt,save,ink,blue,amber,green,label,faint,write,keys,np
import csv
def histories():
    rows=[];paths=[]
    for tag,a,b in [('luong',12200,12500),('iso573',0,300)]:
        for s in [704,705,706]:
            prefix=V/'runs'/f'{tag}_n64_s{s}'
            assert prefix.with_suffix('.done.json').exists()
            data=np.loadtxt(prefix.with_suffix('.frames.csv'),skiprows=1,delimiter=',')
            window=data[(data[:,0]>=a)&(data[:,0]<=b)]
            assert len(window)==301 and np.max(abs(window[:,1]-573.15))<1.e-7
            cids=set();handoff=set();dissolved=set();bids=set()
            with prefix.with_suffix('.events.csv').open() as f:
                for r in csv.DictReader(f):
                    if float(r['time_s'])>b:break
                    i=int(r['id'])
                    if r['event']=='register_independent_C':cids.add(i)
                    if r['event']=='handoff_AB':bids.add(i)
                    if i in cids:
                        if r['event']=='handoff_BC':handoff.add(i)
                        if r['event']=='dissolved':dissolved.add(i)
            assert not (handoff & dissolved)
            rows.append(dict(protocol=tag,seed=s,dwell_start_s=a,dwell_end_s=b,hold_K=573.15,
                             initial_XB=round(window[0,3],9),initial_XC=round(window[0,4],9),
                             final_XB=round(window[-1,3],9),final_XC=round(window[-1,4],9),
                             AB_handoffs_to_end=len(bids),C_registered_to_end=len(cids),
                             C_handoff_to_end=len(handoff),C_dissolved_to_end=len(dissolved)))
            if s==704:paths.append(data[data[:,0]<=b,:2])
    write('matched_dwell.csv',rows)
    f,(a,b)=plt.subplots(1,2,figsize=(10.75,3.85),gridspec_kw={'width_ratios':[1.4,1]})
    f.subplots_adjust(left=.08,right=.99,bottom=.19,top=.75,wspace=.47)
    f.text(.015,.955,'Same final hold at 573.15 K for 300 s',fontsize=17,weight='bold')
    f.text(.987,.956,'Model only   /   64³   /   3 seeds',ha='right',color=label,fontsize=11)
    t,T=paths[0].T
    a.step(t/60,T,where='post',color=green,lw=2)
    a.plot([12200/60,12500/60],[573.15]*2,color=ink,lw=4,solid_capstyle='butt')
    a.plot(12200/60,573.15,'o',color=ink,markersize=7)
    a.set_ylabel('Temperature (K)');a.grid(axis='y',color=faint)
    a.set_xlim(-2,215);a.set_xticks([0,50,100,150,200]);a.set_ylim(354,600)
    a.set_yticks([373.15,423.15,473.15,523.15,573.15],[373,423,473,523,573])
    a.set_xlabel('Elapsed time, stepped protocol (min)')
    a.text(9,468,'Stepped heating',color=green,fontsize=12,weight='bold')
    a.annotate('Direct start',xy=(12200/60,573.15),xytext=(128,579),va='center',ha='center',
               arrowprops=dict(arrowstyle='->',lw=1.2,color=ink),weight='bold')
    b.set_title('End of the final hold',loc='left',pad=8)
    for j,(tag,name) in enumerate([('luong','Stepped'),('iso573','Direct')]):
        v=[r for r in rows if r['protocol']==tag]
        xb=np.mean([r['final_XB'] for r in v]);xc=np.mean([r['final_XC'] for r in v])
        assert np.isclose(xb+xc,1) and (xb==1 or xc==1)
        b.barh(j,100*xb,height=.6,color=blue)
        b.barh(j,100*xc,left=100*xb,height=.6,color=amber)
        b.text(50,j,'Cubic' if xb>xc else 'Trigonal',color='white',ha='center',va='center',weight='bold')
    b.set_yticks([0,1],['Stepped','Direct']);b.set_ylim(1.6,-.6);b.set_xlim(0,100);b.set_xticks([0,50,100])
    b.set_xlabel('Mean phase fraction (%)')
    save(f,'history')
if __name__=='__main__':histories()
