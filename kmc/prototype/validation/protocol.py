"""Reproduce archived observation clocks without loading any earlier model results."""
import numpy as np, json, hashlib, os, sys, time
from pathlib import Path
def load_grid(m,tag):
    if tag.startswith('fine'):
        rate=int(tag[4:])/10.
        temp=np.r_[m.cfg['start_K'],np.arange(301.5,600,.5),600]
        return (temp-temp[0])/rate,temp,rate,2.
    q=json.loads((m.ROOT/'protocols'/f'{tag}.json').read_text())
    return np.array(q['time_s'],float),np.array(q['T_K'],float),0.,1.
def prepare(m,tag):
    grid=load_grid(m,tag)
    dest=m.mesh/(tag+'.me')
    if dest.is_file() and dest.with_suffix('.me.json').exists() and m.digest(dest)==json.loads(dest.with_suffix('.me.json').read_text())['sha256']:return dest
    orig=m.src(26)
    start=orig.index('    target=')
    end=orig.index('    trace,_=')
    code=orig[:start]+'    t,temp,rate,frame_s=validation_grid\n'+orig[end:]
    code=code.replace("cfg['observation']['frame_s']","frame_s").replace("path=OUT/(basename(rate)+'.me')","path=validation_dest")
    env={**vars(m),'validation_grid':grid,'validation_dest':dest}
    exec(code,env)
    env['prepare'](0)
    return dest
def run_schedule(m,args):
    tag=args[0];print('ME',tag,flush=True)
    me=prepare(m,tag)
    if len(args)<2:return
    N=int(args[1])
    seeds=[int(x) for x in args[2:]] or [704,705,706]
    runs=[(tag,me,N,s) for s in seeds]
    if tag.startswith('fine'):
        m.launch(runs,3,m.kernel,'half_K')
    else:
        from thermal import make_engine
        m.launch(runs,3,make_engine(m.kernel),'piecewise')
