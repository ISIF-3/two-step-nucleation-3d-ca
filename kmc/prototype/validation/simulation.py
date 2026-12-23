"""Fixed-material tests, using the executable cells of the frozen GST notebook."""
import hashlib, pathlib, json, os, sys, time, csv, tempfile, subprocess, contextlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
for env in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[env]='1'
ROOT=Path(__file__).resolve().parent
D=ROOT.parent
os.chdir(D)
notebook=D/'GST225_Kato_Spatial_WF99.ipynb'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def src(j):return ''.join(cells_nb[j]['source'])
cells_nb=json.loads(notebook.read_text())['cells']
for j in [2,4,6,8,9,11,12,14,15,17,18,19,20,22,25,26,28,30,32,34,36,38,40,41]:
    exec(compile(src(j),f"prototype cell {j}",'exec'))
assert key=='2e972c0b8668' and hashlib.sha256(kernel.encode()).hexdigest()=='ada889e2a40225f3b6524f26d739f8da5ad9ef8e4b5313c57f5435f8dcc9ed79'
KATO=OUT.resolve()
os.chdir(ROOT)
raw=ROOT/'runs';raw.mkdir(exist_ok=True)
mesh=ROOT/'clocks';mesh.mkdir(exist_ok=True)
def launch(work,workers,engine,variant):
    binary=build(engine).resolve()
    code_hash=hashlib.sha256(engine.encode()).hexdigest()
    def simulate(job):
        tag,me,N,seed=job
        prefix=raw/f"{tag}_n{N}_s{seed}"
        meta=prefix.with_suffix('.done.json')
        sig=dict(case=tag,seed=seed,N=N,input=digest(input_file if input_file.is_absolute() else D/input_file),engine=code_hash,me=digest(me),variant=variant)
        if meta.exists():
            complete=json.loads(meta.read_text())
            if sig==complete['signature'] and all((raw/path).is_file() and digest(raw/path)==h for path,h in complete['hashes'].items()):
                print('Verified',prefix.name,flush=True);return
        lib=ct.CDLL(str(binary))
        lib.run.argtypes=(ct.c_char_p,ct.c_char_p,ct.c_int,ct.c_int,GetGeom,Critical)
        lib.run.restype=ct.c_int
        print('Start',prefix.name,flush=True)
        if lib.run(os.fsencode(me),os.fsencode(str(prefix)+'.part'),N,seed,*callbacks(N)): raise RuntimeError(prefix)
        f=next(csv.DictReader(open(str(prefix)+'.part.stats.csv')))
        assert int(f['seed'])==seed and int(f['N'])==N and float(f['max_handoff_vox_err'])==0.
        assert int(f['atom_attempts'])==int(f['atom_accepted'])+int(f['atom_rejected'])
        hashes={}
        for tmp in raw.glob(prefix.name+'.part.*'):
            dest=tmp.with_name(tmp.name.replace('.part.','.'))
            tmp.replace(dest);hashes[dest.name]=digest(dest)
        meta.write_text(json.dumps(dict(signature=sig,hashes=hashes),indent=2))
        print('Done',prefix.name,'wall',round(float(f['wall_s']),2),'B',f['B01_K'],'C',f['C01_K'],flush=True)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(simulate,work))
def kato(rates,N,seeds):
    return [(basename(r),KATO/(basename(r)+'.me'),N,sd) for r in rates for sd in seeds]
if __name__=='__main__':
    if sys.argv[1]=='volume':
        launch(kato([.6,1.1,1.6,2.5],int(sys.argv[2]),[701,702,703]),int(sys.argv[3]),kernel,'unmodified')
    elif sys.argv[1]=='fresh':
        launch(kato([float(sys.argv[2])],64,[704,705,706]),3,kernel,'unmodified')
    else:
        from protocol import run_schedule
        # Two queues can request the same protocol. Only one may write its files.
        import fcntl
        with (mesh/(sys.argv[1]+'.lock')).open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            run_schedule(sys.modules[__name__],sys.argv[1:])
