"""Redraw the paired GST maps or regenerate the histories with the published notebook.

Linux / WSL with a C++17 compiler and Python 3.11+. No network access required.
Recalculation always uses a new folder. Only independent seed histories run in parallel.
"""
import os
for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'
from pathlib import Path
import argparse
import csv
import gzip
import json
import math
import multiprocessing as mp
import shutil
from datetime import datetime
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PARAMS = ROOT / 'gst225_parameters.json'
NOTEBOOK = ROOT / 'Two_Step_Nucleation_KMC_3D_CA.ipynb'
TEMPERATURES = (300, 305, 310, 315, 320, 325, 330, 335, 340, 350, 360, 375, 400,
                425, 450, 475, 500, 510, 520, 525, 530, 540, 550, 575, 600)
PROTOCOLS = ('isothermal', 'ramp_hold')
FIELDS = ('protocol', 'target_K', 'hold_s', 'seed', 'X_A', 'X_B', 'X_C', 'method')
SEEDS = tuple(range(701, 709))
MODEL = {'__name__': '__main__'}


def define_model(destination):
    """Execute only the definitions and the embedded model checks, never the pilot sweep."""
    original = Path.cwd()
    try:
        os.chdir(destination)
        shutil.copy2(PARAMS, PARAMS.name)
        for i, cell in enumerate(json.loads(NOTEBOOK.read_text(encoding='utf8'))['cells']):
            if cell['cell_type'] != 'code':
                continue
            code = ''.join(cell['source'])
            if 'traces, timing = execute_comparison()' in code:
                break
            exec(compile(code, f'notebook cell {i}', 'exec'), MODEL)
        else:
            raise ValueError('Cannot identify the end of model definitions.')
        config = MODEL['cfg']
        if tuple(config['ca']['seeds']) != SEEDS or config['solver']['M'] != 600:
            raise ValueError('The archived comparison requires seeds 701–708 and M=600.')
        MODEL['OUT'] = destination
    finally:
        os.chdir(original)


def simulate_seed(job):
    protocol, target, method, seed = job
    result = MODEL['one_run'](SHARED, protocol, target, method, seed)
    path = MODEL['OUT'] / f'{protocol}_{target}_{seed}_{method}.json'
    tmp = path.with_suffix('.part')
    tmp.write_text(json.dumps(result, allow_nan=False))
    tmp.replace(path)
    return path


def extract(path, holds):
    """Read the exact requested hold knots, including the two distinct knots near 11.71 h."""
    trial = json.loads(path.read_text())
    rows = []
    for hold in holds:
        row, = (r for r in trial['trace'] if abs(r['hold_s'] - hold) <= 1e-7)
        phases = [row['X_' + k] for k in 'ABC']
        if not all(-1e-9 <= v <= 1+1e-9 for v in phases) or abs(sum(phases)-1) > 1e-9:
            raise ValueError(f'Invalid volume ledger at {path.name} and {hold} s')
        rows.append({key: hold if key == 'hold_s' else row[key] for key in FIELDS})
    return rows


def simulate(method, path, workers):
    global SHARED
    folder = path.parent / 'histories'
    folder.mkdir(exist_ok=True)
    define_model(folder)
    with gzip.open(path, 'wt', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        writer.writeheader()
        for t in TEMPERATURES:
            for p in PROTOCOLS:
                if t == 300 and p == 'ramp_hold':
                    continue
                SHARED = MODEL['master'](p, t, .6 if p == 'ramp_hold' else None)
                jobs = [(p, t, method, seed) for seed in SEEDS]
                if workers == 1:
                    files = list(map(simulate_seed, jobs))
                else:
                    # Only the immutable thermal history is shared. Each seed builds its own lattice.
                    with mp.get_context('fork').Pool(workers) as pool:
                        files = pool.map(simulate_seed, jobs)
                for file in files:
                    rows = extract(file, MODEL['cfg']['hold_readouts_s'])
                    writer.writerows(rows)
                    if t == 300:
                        writer.writerows(dict(row, protocol='ramp_hold') for row in rows)
                print(method, p, t, 'K complete', flush=True)
                del SHARED


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate', choices=('KMC','CA','both'), help='Recompute from scratch (long run).')
    parser.add_argument('--workers', type=int, choices=range(1,9), default=1)
    parser.add_argument('--check', action='store_true', help='Test the notebook and the time grids only.')
    args = parser.parse_args()
    if args.check:
        with TemporaryDirectory() as d:
            define_model(Path(d))
            for t in TEMPERATURES:
                for p in PROTOCOLS:
                    times, temperatures, origin = MODEL['thermal_input'](p,t,.6)
                    assert temperatures[-1] == t and abs(times[-1]-origin-86400.) < 1e-7
                    assert math.isclose(origin, (t-300)/.6 if p == 'ramp_hold' else 0.)
                    assert all(origin+h in times for h in MODEL['cfg']['hold_readouts_s'])
        print('The model checks and all hold grids passed.')
        return
    out = HERE / 'results' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    out.mkdir(parents=True)
    inputs = {}
    for method in ('CA','KMC'):
        path = HERE / (method.lower()+'_trials.csv.gz')
        if args.simulate in ('both',method):
            path = out / path.name
            simulate(method, path, args.workers)
        inputs[method] = path
    from kmc_map_panels import map_statistics, plot_map_comparison
    stats = map_statistics(inputs['CA'], inputs['KMC'])
    assert len(stats) == 2400 and (stats[['CA_n','KMC_n']].to_numpy()==8).all()
    stats.to_csv(out/'cubic_comparison.csv')
    from sections import sections, grid_windows, seed_composition
    sections(stats, out)
    seed_composition(inputs["CA"], inputs["KMC"], out)
    grid_windows(stats, out / "windows.csv")
    print(plot_map_comparison(inputs['CA'], inputs['KMC'], out))


if __name__ == '__main__':
    main()
