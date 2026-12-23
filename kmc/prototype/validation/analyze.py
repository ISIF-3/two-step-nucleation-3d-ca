"""Fixed-input validation. Never pool experimental observations with repeated seeds."""
from pathlib import Path
import csv, hashlib, json, functools, itertools, sys
import numpy as np

V=Path(__file__).resolve().parent
D=V.parent
K=D/'results/2e972c0b8668'
OUT=V/'summary'
OUT.mkdir(exist_ok=True)
def read(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(file, rows):
    if not rows:return
    with (OUT/file).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
@functools.lru_cache(None)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def clean(x):
    return round(float(x),8) if np.isfinite(x) else ''
obs={int(o['observation_id']):o for o in read(V/'observations.csv')}
assert len(obs)==25
def expected():
    for r in ['06','11','16','25']:
        for n,s in itertools.product([32,48,64],[701,702,703]):
            yield 'r'+r,n,s
    for r in ['06','25']:
        for s in [701,702,703]:yield 'fine'+r,64,s
    for tag in ['r25','li2','li3','luong','iso423','iso473','iso523','iso573','iso588']:
        for s in [704,705,706]:yield tag,64,s
def load(tag,n,seed):
    original=tag.startswith('r') and n==64 and seed<704
    stem=K/f'{tag}_s{seed}' if original else V/'runs'/f'{tag}_n{n}_s{seed}'
    p=lambda ext:stem.with_suffix('.'+ext)
    if not p('done.json').exists():return None
    meta=json.loads(p('done.json').read_text())
    sig=meta['signature']
    assert sig['input']==sha(D/'gst225_parameters.json') and sig['N']==n and sig['seed']==seed
    me=(K if tag.startswith('r') else V/'clocks')/(tag+'.me')
    assert sig['me']==sha(me)
    hashes=meta.get('hashes',meta.get('sha256'))
    for f,expected_sha in hashes.items():
        path=p(f) if original else stem.parent/f
        assert sha(path)==expected_sha,path
    s=read(p('stats.csv'))[0]
    assert int(s['N'])==n and int(s['seed'])==seed
    assert int(s['atom_attempts'])==int(s['atom_accepted'])+int(s['atom_rejected'])
    assert float(s['max_handoff_vox_err'])==0 and float(s['max_cell_err'])<1e-10
    f=np.loadtxt(p('frames.csv'),delimiter=',',skiprows=1,ndmin=2)
    assert f[0,0]==0 and np.all(np.diff(f[:,0])>0) and np.isfinite(f).all()
    mass_err=abs(f[:,2:].sum(axis=1)-1).max()
    assert f[:,2:].min()>-1e-9 and mass_err<1e-9
    if tag.startswith(('r','fine')):
        rate=int(tag[-2:])/10.
        assert np.isclose(f[-1,1],600) and np.max(abs(f[:,1]-301.15-rate*f[:,0]))<1e-7
        assert np.max(abs(f[:-1,0]-2*np.arange(len(f)-1)))<1e-7
        if not original:
            assert sig['engine']=='ada889e2a40225f3b6524f26d739f8da5ad9ef8e4b5313c57f5435f8dcc9ed79'
        else:assert sig['source']=='ada889e2a40225f3b6524f26d739f8da5ad9ef8e4b5313c57f5435f8dcc9ed79'
        q=None;edges=None
    else:
        q=json.loads((V/'protocols'/(tag+'.json')).read_text())
        assert np.isclose(f[-1,0],q['time_s'][-1])
        assert np.max(abs(f[:,1]-np.interp(f[:,0],q['time_s'],q['T_K'])))<1e-7
        edges=np.loadtxt(p('edges.csv'),delimiter=',',skiprows=1,ndmin=2)
        assert np.all(np.diff(edges[:,0])>=0)
        assert np.max(abs(edges[:,1]-np.interp(edges[:,0],q['time_s'],q['T_K'])))<1e-6
        assert np.max(abs(edges[:,4:].sum(axis=1)-1))<1e-9
        assert np.array_equal((edges[:,4:]>=edges[:,2:3])@[1,2,4],edges[:,3])
    audit.append(dict(tag=tag,N=n,seed=seed,origin='existing' if original else 'new',
                     frames=len(f),max_sum_error=mass_err,
                     **{k:s[k] for k in ['wall_s','max_cell_err','max_ledger_err','max_handoff_vox_err','atom_attempts','atom_accepted','atom_rejected']},
                     clock_sha256=sig['me'],engine_sha256=sig.get('engine',sig.get('source'))))
    return s,f,q,edges
def ramp(tag,n,seed,s,f):
    rate=int(tag[-2:])/10.
    group='fine' if tag.startswith('fine') else ('fresh' if seed>703 else f'box{n}')
    for phase,col,letter in [('cubic',3,'B'),('trigonal',4,'C')]:
        o=next(x for x in obs.values() if x['study']=='Kato2005' and float(x['nominal_rate_K_s'])==rate and x['observed']==phase)
        ref=float(o['temperature_K'])
        for level,clock in [(.001,'frame'),(.01,'frame'),(.05,'frame'),(.01,'event')]:
            if clock=='event':
                T=float(s[letter+'01_K'])
                if T<0:T=np.nan
            else:
                hits=f[f[:,col]>=level,1]
                T=hits[0] if hits.size else np.nan
            d=T-ref
            kato.append(dict(group=group,rate_K_s=rate,N=n,seed=seed,phase=phase,threshold_pct=level*100,readout=clock,
                        observation_id=o['observation_id'],experiment_K=ref,model_K=clean(T),error_K=clean(d),
                        detected=int(np.isfinite(d)),within_10_K=int(abs(d)<=10+1e-8),within_20_K=int(abs(d)<=20+1e-8)))
def segments(times,masks,lo,hi):
    # Right-continuous jump process. Do not give a zero-duration contact any weight.
    boundaries=np.r_[lo,times[(times>lo)&(times<hi)],hi]
    mask=masks[np.searchsorted(times,boundaries[:-1],side='right')-1]
    return mask,np.diff(boundaries)
def phases(mask):return '+'.join(c for i,c in enumerate('ABC') if mask & (1<<i))
def compare(mask,observed):
    if observed=='amorphous':return mask==1
    req={'amorphous + cubic':3,'cubic':2,'trigonal':4,'cubic + trigonal':6}[observed]
    return mask&req==req
def external(tag,n,seed,s,f,q,edges):
    oid={'li2':[50],'li3':[51],'luong':range(57,66),'iso423':[52],'iso473':[30,53],'iso523':[54],'iso573':[55],'iso588':[31]}
    for level in [.001,.01,.05]:
        e=edges[edges[:,2]==level]
        times=np.r_[0.,e[:,0]];masks=np.r_[1,e[:,3].astype(int)]
        assert np.array_equal(masks[np.searchsorted(times,f[:,0],side='right')-1],(f[:,2:]>=level)@[1,2,4]),(tag,seed,level)
        b=e[(e[:,3].astype(int)&2)>0]
        t0,T0=b[0,:2] if len(b) else (np.nan,np.nan)
        c=e[(e[:,3].astype(int)&4)>0]
        holds=[]
        for T,lo,hi in q['holds']:
            mask,dt=segments(times,masks,lo,hi)
            bp=dt[(mask&2)>0].sum()
            holds.append((T,lo,hi,bp))
        onset=next((T for T,lo,hi,bp in holds if bp>0),np.nan)
        for i in oid[tag]:
            o=obs[i];Tm=float(o['temperature_K']);x=o['observed']
            lo,hi=[float(o[u]) for u in ('time_lo_s','time_hi_s')]
            assert any(abs(Tm-T)<1e-7 and abs(hi-h)<1e-7 and (lo==hi or abs(lo-l)<1e-7) for T,l,h,_ in holds)
            endmask=int(masks[np.searchsorted(times,hi,side='right')-1])
            if lo<hi:
                m,dt=segments(times,masks,lo,hi)
                dur=dt[compare(m,x)].sum()
                share=dur/(hi-lo)
                any_match=dur>0;full_match=not np.any((~compare(m,x))&(dt>0))
            else:
                any_match=full_match=compare(endmask,x);dur=share=np.nan
            # A first report is a stronger constraint than merely observing B on that plateau.
            first=i in [50,51,58]
            prior=[bp/(h-l) for _,l,h,bp in holds if h<=lo]
            possible=any_match and (not first or not any(v>=1-1e-12 for v in prior))
            robust=full_match and (not first or not any(v>0 for v in prior))
            valid='assumed_isothermal' if lo==hi else ('first_positive' if first else 'phase')
            ext.append(dict(tag=tag,seed=seed,threshold_pct=100*level,observation_id=i,study=o['study'],
                         criterion=valid,observed=x,temperature_K=Tm,lo_s=lo,hi_s=hi,
                         model_first_B_event_K=clean(T0),model_first_B_event_s=clean(t0),model_first_B_hold_K=clean(onset),
                         first_hold_error_K=clean(onset-Tm) if first else '',
                         model_first_C_event_K=clean(c[0,1]) if len(c) else '',model_end=phases(endmask),
                         match_duration_s=clean(dur),match_fraction_of_hold=clean(share),phase_any=int(any_match),
                         phase_throughout=int(full_match),compatible=int(possible),robust=int(robust)))
def metrics():
    keys=['group','phase','threshold_pct','readout']
    key=lambda r:tuple(r[k] for k in keys)
    for k,v in itertools.groupby(sorted(kato,key=key),key):
        rows=list(v)
        for rate in [0.,.6,1.1,1.6,2.5]:
            part=[r for r in rows if not rate or r['rate_K_s']==rate]
            if not part:continue
            err=[r['error_K'] for r in part if r['detected']]
            yield dict(zip(keys,k),rate_K_s=rate or 'all',n=len(part),detected=len(err),
                       within_10_K=sum(r['within_10_K'] for r in part),within_20_K=sum(r['within_20_K'] for r in part),
                       detected_MAE_K=clean(np.mean(np.abs(err))) if err else '',
                       detected_bias_K=clean(np.mean(err)) if err else '',
                       detected_SD_K=clean(np.std(err,ddof=1)) if len(err)>1 and rate else '')
if __name__=='__main__':
    audit=[];kato=[];ext=[];missing=[]
    for triplet in expected():
        item=load(*triplet)
        if not item:missing.append(triplet);continue
        if item[2] is None:ramp(*triplet,*item[:2])
        else:external(*triplet,*item)
    required=[e for e in missing if '--all' in sys.argv or not e[0].startswith('iso')]
    if required and '--partial' not in sys.argv:raise SystemExit(f'Incomplete runs: {required}')
    seen={(z['tag'],z['N'],z['seed']) for z in audit}
    assert len(seen)==len(audit) and len(seen)+len(missing)==69
    if not required:
        assert sum(not j['tag'].startswith('iso') for j in audit)==54
        assert len([r for r in ext if r['criterion']!='assumed_isothermal'])==3*3*11
        assert len(kato)==45*4*2
    primary=[r for r in kato if r['group']=='box64' and r['threshold_pct']==1. and r['readout']=='frame']
    for r in read(K/'seed_onsets.csv'):
        if float(r['threshold_pct'])!=1:continue
        row,=[x for x in primary if x['observation_id']==r['observation_id'] and x['seed']==int(r['seed'])]
        assert row['detected']==int(r['detected'])
        if row['detected']:assert abs(row['model_K']-float(r['first_frame_K']))<1e-7
    results=list(metrics())
    # Only completed protocols may appear in a paper-level interpretation.
    times=[]
    for seed in [704,705,706]:
        for tag in ['li2','li3','luong']:
            if (tag,64,seed) not in seen:continue
            path=V/'runs'/f'{tag}_n64_s{seed}.edges.csv'
            e=np.loadtxt(path,delimiter=',',skiprows=1)
            e=e[e[:,2]==.01]
            t=np.r_[0.,e[:,0],json.loads((V/'protocols'/(tag+'.json')).read_text())['time_s'][-1]]
            masks=np.r_[1,e[:,3].astype(int)]
            dt=np.diff(t)
            a=[r for r in ext if r['seed']==seed and r['tag']==tag and r['threshold_pct']==1 and r['criterion']=='first_positive'][0]
            trace=np.loadtxt(path.with_suffix('').with_suffix('.frames.csv'),delimiter=',',skiprows=1)
            onhold=trace[(trace[:,0]>=a['lo_s'])&(trace[:,0]<=a['hi_s'])]
            times.append(dict(protocol=tag,seed=seed,first_B_s=a['model_first_B_event_s'],first_B_K=a['model_first_B_event_K'],
                          reported_hold_start_s=a['lo_s'],reported_hold_end_s=a['hi_s'],reported_first_B_K=a['temperature_K'],
                          first_C_K=a['model_first_C_event_K'],min_B_frame_during_reported_hold=onhold[:,3].min(),
                          max_B_frame_during_reported_hold=onhold[:,3].max(),AB_overlap_s=dt[masks&3==3].sum(),
                          BC_overlap_ms=1000*dt[masks&6==6].sum()))
    write('step_timing.csv',times)
    write('audit.csv',audit);write('ramp.csv',kato);write('ramp_metrics.csv',results);write('external.csv',ext)
    write('run_status.csv',[dict(tag=t,N=n,seed=seed,role='conditional' if t.startswith('iso') else 'main',
                             verified=int((t,n,seed) in seen)) for t,n,seed in expected()])
    print(len(audit),'verified',len(missing),'outstanding',len(required),'required')
    for r in results:
        if r['rate_K_s']=='all' and r['threshold_pct']==1. and r['readout']=='frame':
            print(*(r[k] for k in ['group','phase','detected','n','within_20_K','detected_MAE_K']))
