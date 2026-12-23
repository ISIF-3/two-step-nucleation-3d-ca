"""Make a two-window, three-view GIF from actual post-event WF99 snapshots."""
import argparse
import csv
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
INK = "#152d3e"
TEXT = "#3e586b"
RULE = "#dbe6eb"
PEN = ["#6a89a2", "#de890a", "#00897c"]
PHASES = ("Parent", "Metastable", "Stable")
WIDTH, HEIGHT = 1180, 494
SS = 2


def compile_renderer():
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)/"paint.so"
        subprocess.run(["c++", "-O3", "-std=c++17", "-fPIC", "-shared",
                        str(HERE/"voxel.cpp"), "-o", str(dest)], check=True)
        lib = ct.CDLL(str(dest))
        lib.paint.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int, ct.c_int,
                              ct.c_double, ct.c_double, ct.c_double, ct.c_int, ct.c_void_p]
        lib.paint.restype = None
        return lib


@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans" + ("-Bold" if bold else "") + ".ttf", size * SS)


def text(d, x, y, value, size=18, colour=INK, bold=False, anchor="lm"):
    d.text((round(x*SS), round(y*SS)), str(value), font=font(size, bold), fill=colour, anchor=anchor)


def line(d, xy, colour=RULE, width=1):
    d.line([(round(SS*x), round(SS*y)) for x, y in xy], colour, width=round(width*SS), joint="curve")


def dot(d, x, y, r, colour):
    d.ellipse(tuple(round(SS*a) for a in (x-r,y-r,x+r,y+r)), fill=colour)


DEFAULT_RGB = ((168,190,207), (246,173,48), (15,163,145))


def cube(lib, image, bc, x, y, mode, rgb=DEFAULT_RGB, height=290):
    n = bc.shape[0]
    if n % 2 or n < 2 or bc.shape != (n,n,n,2) or mode not in (0,1,2,3):
        raise ValueError("Expected an even cubic B/C lattice and a valid view")
    half = n // 2
    bc = np.ascontiguousarray(bc, dtype=np.float32)
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8).reshape(3, 3)
    # Shared fixed camera. A cutaway exposes the central planes, while
    # a separate mask displays all sites at least half occupied by the product.
    az, el = 38., 28.
    a, e = np.deg2rad([az, el])
    unit = height*SS / (n * (np.cos(e) + np.sin(e) * (np.cos(a)+np.sin(a))))
    w = (height+18)*SS
    pixels = np.zeros((w, w, 4), dtype=np.uint8)
    lib.paint(pixels.ctypes.data, bc.ctypes.data, w, w, mode, az, el, unit, n, rgb.ctypes.data)

    def project(v):
        i, j, k = v
        return (x + unit/SS * (-np.sin(a)*i+np.cos(a)*j),
                y + unit/SS * (np.sin(e)*(np.cos(a)*i+np.sin(a)*j)-np.cos(e)*k))

    def wire(front):
        d = ImageDraw.Draw(image)
        for axis in range(3):
            for i in (-half, half):
                for j in (-half, half):
                    if ((i>0 and j>0) != front):
                        continue
                    v = [-half]*3
                    v[(axis+1)%3], v[(axis+2)%3] = i, j
                    start = project(v)
                    v[axis] = half
                    line(d, [start, project(v)], "#7b94a5" if front else "#bfced8", 1)
    if mode:
        wire(False)
    tile = Image.fromarray(pixels)
    image.paste(tile, (int(x*SS)-w//2, int(y*SS)-w//2), tile)
    if mode:
        wire(True)


def intervals(t, f):
    # Ignore the long wait between changes. No lattice states are interpolated.
    # Retain the first and last saved states spanning each local transition.
    for ph in (1, 2):
        lo = int(np.flatnonzero(f[:,ph] > 0)[0])
        hi = int(np.flatnonzero(f[:,ph] > .999)[0])
        ix = np.arange(lo, hi+1)
        assert np.all(np.diff(t[ix]) > 0) and lo < hi
        # Favour slower playback when many voxels change in little time.
        seconds = t[ix] - t[lo]
        wt = .42*seconds/seconds[-1] + .58*(f[ix,ph]-f[lo,ph])/(f[hi,ph]-f[lo,ph])
        picks = np.unique(ix[np.searchsorted(wt, np.linspace(0, 1, 90))])
        yield ph, lo, hi, picks


def percent(v):
    if 0 < v < .001:
        return "<0.1%"
    if .999 < v < 1.:
        return ">99.9%"
    return f"{v*100:.1f}%"


def render(lib, data, protocol, k, ph, lo, hi):
    t, f, bc = data
    im = Image.new("RGB", (WIDTH*SS, HEIGHT*SS), "white")
    d = ImageDraw.Draw(im)
    source, product = "ABC"[ph-1:ph+1]
    text(d, 27, 38, f"{source} → {product}", 32, INK, True)
    text(d, 172, 39, protocol, 21, TEXT)
    text(d, WIDTH-28, 39, f"t = {t[k]:.6f} s", 25, INK, True, "rm")
    line(d, [(27,73),(WIDTH-27,73)], RULE, 1.5)
    text(d, 181, 106, "3D cutaway", 21, INK, True, "mm")
    text(d, 533, 106, "Phase " + product, 21, PEN[ph], True, "mm")
    text(d, 935, 106, "Volume fraction (%)", 21, INK, True, "mm")
    grid = np.ascontiguousarray(bc[k], dtype=np.float32) / 255.
    cube(lib, im, grid, 181, 282, 0)
    cube(lib, im, grid, 533, 282, ph)
    text(d, 181, 462, "32³   ·   20.6 nm", 18, TEXT, False, "mm")
    text(d, 533, 462, f"{PHASES[ph]}   {percent(f[k,ph])}", 20, INK, True, "mm")
    x0, x1, y0, y1 = 782, 1142, 147, 365
    dt = t[hi] - t[lo]
    scale, label = (1e6, "µs") if dt < .001 else (1e3, "ms") if dt < 1. else (1., "s")
    span = dt*scale
    xvals = x0 + (x1-x0)*(t[lo:hi+1] - t[lo])/dt
    yvals = y1 - f[lo:hi+1]*(y1-y0)
    pos = k-lo
    for a in (0,25,50,75,100):
        y = y1 - a*(y1-y0)/100
        text(d,x0-13,y,str(a),16,TEXT,False,"rm")
        line(d,[(x0,y),(x1,y)])
    for a in (0,.25,.50,.75,1.):
        x = x0+a*(x1-x0)
        line(d,[(x,y1),(x,y1+5)],TEXT)
        text(d,x,y1+20, f"{span*a:.{0 if span>50 else 1}f}" if a else "0",15,TEXT,False,"mm")
    text(d, 960, 418, f"Time in this window ({label})", 17,TEXT,False,"mm")
    line(d,[(xvals[pos],y0),(xvals[pos],y1)],"#b1c4d0",1)
    for j in (ph-1, ph):
        pts = list(zip(xvals, yvals[:,j]))
        line(d,pts,("#d1dfe9","#f8dfb4","#b0e2dc")[j],3)
        if pos:
            line(d,pts[:pos+1],PEN[j],3.5)
        dot(d,*pts[pos],7,"white")
        dot(d,*pts[pos],5,PEN[j])
    for j,x in enumerate((741,881,1023)):
        dot(d,x,462,6,PEN[j])
        text(d,x+14,462, f"{'ABC'[j]} {percent(f[k,j])}",17,INK,True)
    return im.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trajectory",type=Path)
    ap.add_argument("--output",type=Path,required=True)
    args = ap.parse_args()
    with np.load(args.trajectory) as z:
        t, f, bc = z['time_s'], z['fractions'], z['bc']
        hot = float(z["hot"])
        temperature = np.interp(t,z['thermal_s'],z['thermal_K'])
        nsteps = z["steps"]
    assert bc.shape[1:]==(32,32,32,2)
    assert np.max(abs(bc.mean(axis=(1,2,3))/255.-f[:,1:])) < 1e-5
    title = "Isothermal hold" if hot==100 else "300 → 600 K in 60 s   ·   Hold"
    frames, times, rows = [], [], []
    lib = compile_renderer()
    data = t, f, bc
    windows = list(intervals(t,f))
    # A common palette keeps the same phase colour throughout playback.
    reference = Image.new("RGB", (WIDTH, 4 * HEIGHT))
    for row,(ph,lo,hi,picks) in enumerate(windows):
        for col,k in enumerate((picks[len(picks)//3],picks[2*len(picks)//3])):
            label = title + f"   ·   {temperature[k]:.0f} K"
            reference.paste(render(lib,data,label,k,ph,lo,hi),(0,(row*2+col)*HEIGHT))
    palette = reference.quantize(colors=248,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    for ph,lo,hi,picks in windows:
        print("ABC"[ph], lo, hi, t[lo],t[hi],len(picks), flush=True)
        for k in picks:
            label = title + f"   ·   {temperature[k]:.0f} K"
            frame = render(lib,data,label,k,ph,lo,hi)
            frames.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
            times.append(600 if k==lo else 1050 if k==hi else 60)
            rows.append([len(rows)+1, "ABC"[ph],k,nsteps[k],t[k],temperature[k], *f[k]])
    args.output.parent.mkdir(exist_ok=True,parents=True)
    frames[0].save(args.output,save_all=True,append_images=frames[1:],loop=0,
                   duration=times,optimize=True,disposal=1)
    with args.output.with_suffix(".csv").open("w",newline="") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(["frame","growing_phase","snapshot","kmc_step","time_s","T_K","A","B","C"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
