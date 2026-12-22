"""Run an event-resolved WF99 movie using the virtual material from the root CA notebook."""
import argparse
import contextlib
import json
import tempfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WF = ROOT / "kmc/wf99/GST225_Growth_Probability_WF_KMC.ipynb"
CA = ROOT / "Two_Step_Nucleation_3D_CA.ipynb"


def get_input():
    cfg = json.loads((ROOT / "parameters.json").read_text())
    cfg["ca"]["cells_per_edge"] = 32
    cfg["ca"]["seeds"] = [cfg["ca"]["seed"]]
    cfg["alpha_A"] = 1.
    cfg["growth"] = dict(handoff="probability", p_min=.99, speed="WF")
    cfg["observation"] = dict(stop_at=None, frame_s=2., threshold=.01)
    cfg["protocols"] = cfg["thermal"]["protocols"]
    # The root material uses complete wetting and equal atomic volumes.
    m = cfg["material"]
    assert len(set(m["volume_A3_atom"].values())) == 1
    s = m["sigma_mJ_m2"]
    s["AC"] = {k: s["AB"][k] + s["BC"][k] for k in ("at_reference", "slope_per_K")}
    return cfg


class Recorder:
    def __init__(self):
        self.data = []
        self.counts = np.zeros(3)

    def record(self, ca, at, force=False):
        count = ca.nphase + ca._phase_correction
        # Save finer detail during initial nucleation and the final few voxels.
        change = np.max(abs(count - self.counts))
        if not force and change < (8 if count.max() > .98 * ca.tags.size else 96):
            return
        if self.data and self.data[-1][0] == at and self.data[-1][1] == ca.steps:
            return
        cells = np.column_stack([ca.tags == 0, ca.tags > 0, ca.tags < 0]).astype(float)
        for site, parcels in ca.partial.items():
            cells[site] = 0
            for (tag, _, _), part in parcels.items():
                cells[site, 0 if tag == 0 else 1 if tag > 0 else 2] += part
        np.testing.assert_allclose(cells.sum(axis=1), 1., atol=1e-10, rtol=0)
        np.testing.assert_allclose(cells.sum(axis=0), count, atol=1e-8, rtol=0)
        # Only the display grid is quantized. Fractions use full parcel precision.
        grid = np.rint(cells[:, 1:] * 255).astype('u1').reshape((ca.N,)*3+(2,))
        self.data.append((float(at), ca.steps, cells.mean(axis=0), grid))
        self.counts = count.copy()


def load(cfg):
    ns = {"__name__": "__main__"}
    def code(nb, i):
        return "".join(nb[i]["source"])
    root = json.loads(CA.read_text())["cells"]
    kmc = json.loads(WF.read_text())["cells"]
    # Only execute model definitions and the notebook self-checks. Never run the GST protocol.
    with tempfile.TemporaryDirectory() as scratch, contextlib.chdir(scratch):
        Path("gst225_parameters.json").write_text(json.dumps(cfg))
        for i, cell in enumerate(kmc):
            if cell["cell_type"] != "code":
                continue
            src = code(kmc, i)
            if "# RUN_PROTOCOLS" in src:
                break
            if "class ComparisonCA(" in src:
                # Passive callback after the event. No extra random numbers or time steps.
                hook = "            now = at"
                assert src.count(hook) == 1
                src = src.replace(hook, hook + "\n            if hasattr(self, 'recorder'): self.recorder.record(self, now)")
            exec(compile(src, f"WF99 cell {i}", "exec"), ns)
        exec(compile(code(root, 11), "CA thermal program", "exec"), ns)
    return ns


def run(ns, cfg, protocol, work, seeds):
    h, s = cfg["thermal"], cfg["solver"]
    t, T, hot = ns["thermal_program"](
        protocol, h["target_K"], h["hold_s"], ramp_start_K=h["start_K"],
        ramp_s=h["ramp_s"], cool_s=h["cool_s"], storage_K=h["storage_K"],
        storage_s=h["storage_s"], max_step_K=s["max_step_K"],
        points_per_decade=s["points_per_decade"])
    ev = ns["evaluate"]
    trace, _ = ns["parent_first_passage"](t, T, ev, M=s["M"], rtol=s["rtol"], atol=s["atol"])
    ns["snap_roundoff"](dict(t=t, trace=trace))
    cohorts = ns["critical_bulk_cohorts"](t, T, ev, M=s["M"], fresh_substeps=s["fresh_B_substeps"])
    print(protocol, "ME complete", len(t), flush=True)
    expected = sum(sum(r.kinetic.values()) + sum(r.thermal.values()) for r in trace)
    expected *= cfg["ca"]["cells_per_edge"]**3 * cfg["ca"]["voxel_volume_A3"] * 1.e-30
    print("Integrated A exposure for an untransformed box", expected, flush=True)
    for seed in seeds:
        name = f"{protocol}_{seed}"
        ca = ns["make_lattice"]("KMC", seed)
        ca.tic = ns["perf_counter"]()
        ca.progress_file = work / (name + ".progress")
        rec = ca.recorder = Recorder()
        rec.record(ca, 0., True)
        frac = np.array(ns["evolve"](ca, t, T, ev, trace, cohorts, set(t)))
        ns["reconcile"](ca)
        rec.record(ca, t[-1], True)
        np.testing.assert_allclose(frac.sum(axis=1), 1., atol=1e-10, rtol=0)
        stamps, steps, fractions, grids = zip(*rec.data)
        np.savez_compressed(work/(name+".npz"), time_s=stamps, steps=steps, fractions=fractions,
                            bc=grids, thermal_s=t, thermal_K=T, knot_fractions=frac, hot=hot)
        summary = {k: frac[np.flatnonzero(t == z)[0]].tolist() for k,z in
                   (("hold",hot), ("cool",hot+h["cool_s"]), ("stored",t[-1]))}
        print(name, len(stamps), ca.steps, summary, dict(ca.counts), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("protocol", choices=["isothermal", "ramp_hold"])
    ap.add_argument("--temperature", type=int, default=450)
    ap.add_argument("--seeds", nargs="+", type=int)
    ap.add_argument("--out", type=Path, default=HERE/"results")
    args = ap.parse_args()
    cfg = get_input()
    low, high = cfg["material"]["valid_T_K"]
    if not low <= args.temperature <= high:
        ap.error("Target outside the input temperature range")
    cfg["thermal"]["target_K"] = args.temperature
    work = args.out.resolve() / str(args.temperature)
    work.mkdir(parents=True, exist_ok=True)
    run(load(cfg), cfg, args.protocol, work, args.seeds or cfg["ca"]["seeds"])


if __name__ == "__main__":
    main()
