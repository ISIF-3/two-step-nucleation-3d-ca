"""Compare the saved clock-reader validation with its continuous ramp."""
import argparse
from analyze import V,K,D,read,write,np,json,sha

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--simulate',action='store_true',help='Compute the reader control if missing.')
args=parser.parse_args()
raw=V/'runs'
tag='r06'
n,seed=32,701
if args.simulate:
    import simulation as m
    from thermal import make_engine
    m.launch([('check06',K/'r06.me',n,seed)],1,make_engine(m.kernel),'clock_test')
old=raw/f'{tag}_n32_s701'
new=raw/'check06_n32_s701'
meta=json.loads(new.with_suffix('.done.json').read_text())
assert meta['signature']==dict(case='check06',N=n,seed=seed,input=sha(D/'gst225_parameters.json'),
    me=sha(K/'r06.me'),engine='2eb4ea6bd355c8403d7b167d3f8e5b6bc619a7ae31e9478c752720e308499777',variant='clock_test')
for name,value in meta['hashes'].items():
    assert name.startswith(new.name+'.') and '/' not in name and sha(raw/name)==value
def files(name):return [p.with_suffix('.'+name+'.csv') for p in (old,new)]
a,b=[np.loadtxt(p,delimiter=',',skiprows=1) for p in files('frames')]
assert np.array_equal(a[:,[0,2,3,4]],b[:,[0,2,3,4]])
assert np.max(abs(a[:,1]-b[:,1]))<1.e-9
s,t=[read(p)[0] for p in files('stats')]
for key in s:
    if key!='wall_s':assert abs(float(s[key])-float(t[key]))<1.e-9,key
v,w=map(read,files('events'))
assert len(v)==len(w)
for first,second in zip(v,w):
    for k in first:
        if k=='T_K':assert abs(float(first[k])-float(second[k]))<1.e-9
        else:assert first[k]==second[k],k
edges=np.loadtxt(new.with_suffix('.edges.csv'),delimiter=',',skiprows=1)
for threshold in (.001,.01,.05):
    e=edges[edges[:,2]==threshold]
    ix=np.searchsorted(e[:,0],a[:,0],side='right')
    assert np.array_equal(np.r_[1,e[:,3]][ix], (a[:,2:]>=threshold)@[1,2,4])
result=dict(rate_K_s=.6,N=n,seed=seed,events=len(v),proposals=s['trials'],frame_count=len(a),
            max_T_difference_K=np.max(abs(a[:,1]-b[:,1])),max_fraction_difference=np.max(abs(a[:,2:]-b[:,2:])))
write('adapter_check.csv',[result]);print(result)
