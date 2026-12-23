"""Independent checks of primary sources, thermal clocks and reported scores."""
from analyze import V,D,OUT,obs,sha,json,np,read,write
import ast
import hashlib
from math import isclose
from thermal import make_engine

sources=V/'sources'
record=json.loads((sources/'provenance.json').read_text())
obs_record=record['observations.csv']
assert sha(V/'observations.csv')==obs_record['subset_sha256']
assert list(obs)==obs_record['observation_ids']
assert [r for r in obs.values() if r['study']=='Kato2005']==read(D/'kato_observations.csv')
benchmark=sources/'earlier_onsets.csv'
assert sha(benchmark)==record['earlier_onsets.csv']['subset_sha256']
assert len(read(benchmark))==8 and all(float(r['alpha_A'])==5e-6 for r in read(benchmark))
param=json.loads((D/'gst225_parameters.json').read_text())
assert param['alpha_A']==5e-6 and param['solver']['M']==600 and param['growth']['p_min']==.99
assert param['growth']['speed']=='WF'
assert obs_record['original_sha256'] in param['provenance'].values()

# Read only the six literal C++ strings. No notebook or KMC execution is needed.
cells=json.loads((D/'GST225_Kato_Spatial_WF99.ipynb').read_text())['cells']
kernel=''
for index in (28,30,32,34,36,38):
    stmt,=ast.parse(''.join(cells[index]['source'])).body
    if index==28:
        assert isinstance(stmt,ast.Assign) and stmt.targets[0].id=='kernel'
    else:
        assert isinstance(stmt,ast.AugAssign) and isinstance(stmt.op,ast.Add) and stmt.target.id=='kernel'
    kernel+=ast.literal_eval(stmt.value)
base=hashlib.sha256(kernel.encode()).hexdigest()
adapter=hashlib.sha256(make_engine(kernel).encode()).hexdigest()
assert base=='ada889e2a40225f3b6524f26d739f8da5ad9ef8e4b5313c57f5435f8dcc9ed79'
assert adapter=='2eb4ea6bd355c8403d7b167d3f8e5b6bc619a7ae31e9478c752720e308499777'
audit=read(OUT/'audit.csv')
assert len(audit)==69 and sum(row['origin']=='new' for row in audit)==57
assert all(r['engine_sha256']==(base if r['tag'].startswith(('r','fine')) else adapter) for r in audit)
assert len(list((V/'clocks').glob('*.me.json')))==10
for meta in sorted((V/'clocks').glob('*.me.json')):
    assert sha(meta.with_suffix(''))==json.loads(meta.read_text())['sha256']
checks=[]
for path in sorted((V/'protocols').glob('*.json')):
    grid=json.loads(path.read_text())
    origin=sources/'schedules'/path.name
    assert sha(origin)==grid['source_sha256']
    orig=json.loads(origin.read_text())['protocols'][0]
    assert all(grid[k]==v for k,v in orig.items())
    t=np.array(grid['time_s']);T=np.array(grid['T_K'])
    assert t[0]==0 and min(np.diff(t))>0 and 300<=min(T)<=max(T)<=600
    for x,lo,hi in grid['holds']:
        assert np.allclose(np.interp([lo,hi],t,T),x) and np.allclose(T[(t>=lo)&(t<=hi)],x)
    signed=V/'clocks'/(path.stem+'.me')
    with signed.open() as f:
        header=f.readline().split()
        assert int(header[0])==len(t) and int(header[-2])==600
        for arr in (t,T):assert np.array_equal(np.fromstring(f.readline(),sep=' '),arr)
    checks.append(dict(case=path.stem,protocol=sha(path),origin=sha(origin),me=sha(signed),n_clock=len(t)))
assert len(checks)==8
write('source_check.csv',checks)
ramp=read(OUT/'ramp.csv')
assert len(ramp)==360
for p,mae,ok,det in [('cubic',8.0666666666667,12,12),('trigonal',17.03636363636,8,11)]:
    orig=[r for r in read(D/'results/2e972c0b8668/seed_onsets.csv') if r['phase']==p and float(r['threshold_pct'])==1.]
    e=[abs(float(r['first_frame_K'])-float(r['Kato_XRD_K'])) for r in orig if int(r['detected'])]
    assert len(orig)==12 and len(e)==det and sum(x<=20 for x in e)==ok and isclose(np.mean(e),mae)
    table=next(x for x in read(OUT/'ramp_metrics.csv') if x['phase']==p and x['rate_K_s']=='all' and x['group']=='box64' and x['threshold_pct']=='1.0' and x['readout']=='frame')
    assert int(table['n'])==12 and int(table['detected'])==det and int(table['within_20_K'])==ok
    assert abs(float(table['detected_MAE_K'])-mae)<1e-7
ext=read(OUT/'external.csv')
for tag,i in (('li2',50),('li3',51),('luong',58)):
    for seed in range(704,707):
        # Recompute using the saved 1 s trace, independently from edge integration.
        A=np.loadtxt(V/'runs'/f'{tag}_n64_s{seed}.frames.csv',delimiter=',',skiprows=1)
        T=A[A[:,3]>=.01][0,1]
        assert isclose(T,float(obs[i]['temperature_K'])-20)
        for h in [x for x in ext if x['tag']==tag and int(x['seed'])==seed and float(x['threshold_pct'])==1.]:
            lo,hi=float(h['lo_s']),float(h['hi_s'])
            f=A[(A[:,0]>=lo)&(A[:,0]<hi),2:]
            ok={'amorphous':(f[:,1]<.01)&(f[:,2]<.01),'cubic':f[:,1]>=.01,
                'amorphous + cubic':np.min(f[:,0:2],axis=1)>=.01,
                'cubic + trigonal':np.min(f[:,1:3],axis=1)>=.01}[h['observed']]
            assert ok.all()==bool(int(h['phase_throughout'])) and ok.any()==bool(int(h['phase_any']))
summary=read(OUT/'external_by_observation.csv')
assert len([r for r in summary if r['study']=='Luong2021' and int(r['robust'])==3])==4
assert len([r for r in summary if r['study']=='Li2019' and int(r['compatible'])==0])==2
table=read(OUT/'step_timing.csv')
assert len(table)==9 and min(float(r['min_B_frame_during_reported_hold']) for r in table)>.99997
assert sorted(round(float(r['BC_overlap_ms']),1) for r in table if r['protocol']=='luong')==[24.0,36.2,44.8]
conditional={int(r['observation_id']): (r['end_704'],r['end_705'],r['end_706'],int(r['compatible']))
             for r in summary if r['criterion']=='assumed_isothermal'}
assert conditional=={30:('B','B','B',3),31:('B','B','B',0),52:('B','B','B',0),
                     53:('B','B','B',3),54:('B','B','C',2),55:('B','B','B',0)}
print('Verified 25 observation rows, 8 schedules, 10 ME clocks, both kernels, Kato metrics, '
      '33 stepped comparisons and 6 conditional endpoints at 1%.')
