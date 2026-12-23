"""Conditional controls and fate of independent C nuclei, by ID and by seed."""
from analyze import V,OUT,write,read,np,csv,obs
from collections import Counter
def analyze(tag,seed):
    stem=V/'runs'/f'{tag}_n64_s{seed}'
    if not stem.with_suffix('.done.json').is_file():return
    fate={};t={};ev=Counter();dt=[]
    with stem.with_suffix('.events.csv').open() as f:
        for r in csv.DictReader(f):
            x=r['event'];i=int(r['id']);ev[x]+=1
            if x=='register_independent_C':
                assert i not in fate
                fate[i]='pending';t[i]=float(r['time_s'])
            elif i in fate and x in ('dissolved','handoff_BC') and fate[i]=='pending':
                fate[i]=x;dt.append((float(r['time_s'])-t[i],x))
    s=read(stem.with_suffix('.stats.csv'))[0]
    count=Counter(fate.values())
    A,B,C=np.loadtxt(stem.with_suffix('.frames.csv'),delimiter=',',skiprows=1)[-1,2:]
    assert abs(A+B+C-1)<1.e-10
    return dict(protocol=tag,seed=seed,independent_C=len(fate),C_dissolved=count['dissolved'],
                C_handoff=count['handoff_BC'],C_unresolved=count['pending'],
                all_BC_handoffs=ev['handoff_BC'],all_AC_handoffs=ev['handoff_AC'],
                first_C_1pct_K=s['C01_K'] if float(s['C01_K'])>=0 else '',
                end_A=round(float(A),11),end_B=round(float(B),11),end_C=round(float(C),11))
def main():
    rows=[]
    for name in ['li2','li3','luong','iso423','iso473','iso523','iso573','iso588']:
        for seed in [704,705,706]:
            row=analyze(name,seed)
            if row:rows.append(row)
    write('nucleus_fates.csv',rows)
    print('Nucleus fate histories',len(rows))
if __name__=='__main__':main()
