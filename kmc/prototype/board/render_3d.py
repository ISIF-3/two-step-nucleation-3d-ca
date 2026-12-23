"""Render the saved GST-225 volume, using the same camera as the virtual KMC example."""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import argparse
import csv
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent
DATA = MODEL / 'results' / '2e972c0b8668'
# Reuse the two cube views, surface shading, and typography from the original GIF.
spec = spec_from_file_location('voxel_views', HERE.parents[2]/'example-results/kmc/render.py')
view = module_from_spec(spec)
spec.loader.exec_module(view)
SS, INK, SUB, RULE = view.SS, view.INK, view.TEXT, view.RULE
text, line, dot, cube = view.text, view.line, view.dot, view.cube
# Use the same phase colours as the GST section, detection plots and equation board.
RGB = ((219, 230, 239), (53, 112, 185), (230, 131, 48))
PEN = ('#8096aa', '#265fa8', '#c26419')
PALE = ('#dbe3ea', '#b3cce9', '#f7d4b1')
NAMES = ('Amorphous', 'Cubic', 'Trigonal')
W, H = 1232, 568
OUT = HERE / 'kato_3d'
FPS = 20


def read_volume():
    with np.load(DATA/'r06_s701.volumes.npz') as f:
        s, v, origin = f['status'], f['bc'], f['origin_xyz']
    cfg = json.loads((MODEL/'gst225_parameters.json').read_text())
    n = cfg['ca']['cells_per_edge']
    edge = n * np.cbrt(cfg['ca']['voxel_volume_A3']) / 10
    t, temperature, target, b, c = s.T
    f = np.column_stack((1-b-c,b,c))
    assert v.shape == (202,n,n,n,2) and n == 64
    assert np.all(np.diff(t)>0) and np.array_equal(target, np.repeat([0,1],101))
    np.testing.assert_allclose(temperature, 301.15+.6*t, atol=1e-8, rtol=0.)
    np.testing.assert_array_equal(s,np.loadtxt(DATA/'section_clock.csv',skiprows=1,delimiter=','))
    np.testing.assert_allclose(v.mean(axis=(1,2,3),dtype=float),f[:,1:],atol=2e-8,rtol=0.)
    assert v.min()>=0 and max(row.sum(axis=-1).max() for row in v) < 1+1e-6
    windows = [np.flatnonzero(target==i) for i in (0,1)]
    with (DATA/'clocks.csv').open() as src:
        spans = {r['phase']:float(r['growth_10_90_s']) for r in csv.DictReader(src)
                 if r['seed']=='701' and float(r['rate_K_s'])==.6}
    for p, ix in enumerate(windows,1):
        np.testing.assert_allclose(t[ix[90]]-t[ix[10]],spans[NAMES[p].lower()],atol=1e-9,rtol=0.)
        assert np.all(np.diff(f[ix,p])>0)
    end = np.loadtxt(DATA/'r06_s701.frames.csv',skiprows=1,delimiter=',')[-1,0]
    # A single periodic translation, never a moving camera or an interpolated state.
    shift = tuple(n//2-origin)
    with np.load(DATA/'r06_s701.nucleus_plane.npz') as cross:
        plane = cross['bc']
    def grid(k):
        bc = np.roll(v[k],shift,axis=(0,1,2))
        np.testing.assert_array_equal(bc[:,:,n//2],plane[k])
        return np.clip(bc,0,1,out=bc)
    return t,temperature,f,windows,edge,grid,end


def graph(d, t, f, p, ix, k):
    x0, x1, top, bottom = 811, 1195, 151, 367
    j = k-ix[0]
    scale, unit = (1.,'s') if p==1 else (1000.,'ms')
    times = (t[ix]-t[ix[0]])*scale
    span = times[-1]
    xs = x0+(x1-x0)*times/span
    ys = bottom-(bottom-top)*f[ix]
    for a in (0,25,50,75,100):
        y = bottom-a*(bottom-top)/100
        text(d,x0-13,y,str(a),16,SUB,anchor='rm')
        line(d,[(x0,y),(x1,y)])
    for a in (0,.25,.50,.75,1.):
        x = x0+a*(x1-x0)
        line(d,[(x,bottom),(x,bottom+5)],SUB)
        text(d,x,bottom+21,f'{span*a:.1f}' if a else '0',16,SUB,anchor='mm')
    text(d,(x0+x1)/2,425,f'Time since {NAMES[p].lower()} reached 0.1% ({unit})',17,SUB,anchor='mm')
    line(d,[(xs[j],top),(xs[j],bottom)],'#8399ab',1.25)
    for i in (p-1,p):
        pts = list(zip(xs,ys[:,i]))
        line(d,pts,PALE[i],3)
        if j:
            line(d,pts[:j+1],PEN[i],3.5)
        dot(d,*pts[j],7,'white')
        dot(d,*pts[j],5,PEN[i])
    for i,x in enumerate((779,928,1075)):
        dot(d,x,470,6,PEN[i])
        text(d,x+13,470,f'{"ABC"[i]} {view.percent(f[k,i])}',17,INK,True)


def sweep(d, t, windows, end, k, p):
    # Keep a global time reference even where the two zoomed intervals differ by 1000x.
    line(d,[(26,500),(W-26,500)],RULE,1.2)
    text(d,27,532,'Full ramp',17,SUB,True)
    x0,x1,y = 171,864,532
    text(d,x0-11,y,'0',16,SUB,anchor='rm')
    text(d,x1+12,y,f'{end:.1f} s',16,SUB)
    xx = lambda sec: x0+(x1-x0)*sec/end
    line(d,[(x0,y),(x1,y)],'#d9e4eb',5)
    for phase,ix in enumerate(windows,1):
        start,finish = xx(t[ix[0]]),xx(t[ix[-1]])
        line(d,[(start,y),(max(finish,start+1),y)],PEN[phase],5)
        line(d,[(start,y-7),(start,y+7)],PEN[phase],2)
    dot(d,xx(t[k]),y,10,'white')
    dot(d,xx(t[k]),y,7,INK)
    if k==windows[0][-1]:
        label = f'Next view   +{t[windows[1][0]]-t[k]:.2f} s'
    else:
        ix = windows[p-1]
        elapsed = t[k]-t[ix[0]]
        label = f'Zoom   +{elapsed:.3f} s' if p==1 else f'Zoom   +{1000*elapsed:.3f} ms'
    text(d,W-27,y,label,18,PEN[p],True,'rm')


def frame(lib, data, p, k):
    t,temp,f,windows,edge,grid,end = data
    im = Image.new('RGB',(W*SS,H*SS),'white')
    d = ImageDraw.Draw(im)
    text(d,27,37,('A → B','B → C')[p-1],32,INK,True)
    text(d,171,38,f'{NAMES[p-1]} → {NAMES[p]}',22,INK,True)
    text(d,553,38,'GST-225   ·   0.6 K/s',19,SUB)
    text(d,946,38,f'{temp[k]:.3f} K',22,PEN[p],True,'rm')
    text(d,W-27,38,f'{t[k]:.6f} s',23,INK,True,'rm')
    line(d,[(27,73),(W-27,73)],RULE,1.5)
    text(d,185,106,'3D cutaway',21,INK,True,'mm')
    text(d,551,106,NAMES[p],21,PEN[p],True,'mm')
    text(d,986,106,'Volume fraction (%)',21,INK,True,'mm')
    bc = grid(k)
    cube(lib,im,bc,185,286,0,RGB,300)
    cube(lib,im,bc,551,286,p,RGB,300)
    text(d,185,470,f'64³   ·   {edge:.2f} nm',18,SUB,anchor='mm')
    text(d,551,470,f'{NAMES[p]}   {view.percent(f[k,p])}',20,PEN[p],True,'mm')
    graph(d,t,f,p,windows[p-1],k)
    sweep(d,t,windows,end,k,p)
    return im.resize((W,H),Image.Resampling.LANCZOS)


def board_panel(lib, data):
    t,temp,f,windows,edge,grid,end = data
    im = Image.new('RGB',(1660*SS,1000*SS),'white')
    d = ImageDraw.Draw(im)
    for p,ix in enumerate(windows,1):
        y = (p-1)*511
        span = t[ix[90]]-t[ix[10]]
        dt = f'{span:.3f} s' if p==1 else f'{1000*span:.3f} ms'
        text(d,16,y+27,f'{NAMES[p-1]} → {NAMES[p]}',40,INK,True)
        text(d,1641,y+27,f'10–90%   ·   {dt}',36,PEN[p],True,'rm')
        for col,i in enumerate((1,10,50,90)):
            k = ix[i]
            x = 207+col*415
            text(d,x,y+95,f'{f[k,p]:.0%}   ·   {temp[k]:.3f} K',32,SUB,anchor='mm')
            cube(lib,im,grid(k),x,y+298,0,RGB,342)
    line(d,[(16,493),(1644,493)],RULE,2)
    im.resize((2490,1500),Image.Resampling.LANCZOS).save(HERE/'kato_3d_stages.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',type=Path,help='Save a few PNGs to this directory instead of encoding.')
    args = parser.parse_args()
    lib = view.compile_renderer()
    data = read_volume()
    t,temp,f,windows,edge,grid,end = data
    if args.preview:
        args.preview.mkdir(parents=True,exist_ok=True)
        for p,ix in enumerate(windows,1):
            for k in ix[[0,10,50,90]]:
                frame(lib,data,p,k).save(args.preview/f'{k}.png')
        return
    board_panel(lib,data)
    # A single colour table keeps static text and surfaces stable between frames.
    sample = Image.new('RGB',(W,6*H))
    for p,ix in enumerate(windows,1):
        for j,k in enumerate(ix[[5,35,77]]):
            sample.paste(frame(lib,data,p,k),(0,((p-1)*3+j)*H))
    palette = sample.quantize(colors=254,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    gif,delay,rows = [],[],[]
    command = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
               '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an',
               '-vcodec','libx264','-crf','16','-preset','veryfast','-threads','2',
               '-pix_fmt','yuv420p','-movflags','+faststart',str(OUT.with_suffix('.mp4'))]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for p,ix in enumerate(windows,1):
            for j,k in enumerate(ix):
                im = frame(lib,data,p,k)
                # Hold the exact end states briefly to mark the cut in physical time.
                repeats = 10 if j==0 else 28 if j==100 else 1
                gif.append(im.quantize(palette=palette,dither=Image.Dither.NONE))
                delay.append(1000*repeats//FPS)
                rows.append((k+1,'ABC'[p],k,t[k],temp[k],t[k]-t[ix[0]],*f[k],delay[-1]))
                encoded = im.tobytes()
                for _ in range(repeats):
                    encoder.stdin.write(encoded)
    if encoder.returncode:
        raise RuntimeError('Video encoding failed')
    gif[0].save(OUT.with_suffix('.gif'),save_all=True,append_images=gif[1:],
                loop=0,duration=delay,disposal=1,optimize=True)
    with OUT.with_suffix('.csv').open('w',newline='') as src:
        writer = csv.writer(src,lineterminator='\n')
        writer.writerow(['frame','product','snapshot','time_s','T_K','window_s','A','B','C','display_ms'])
        writer.writerows(rows)
    print(f'{len(rows)} volume states. Playback {sum(delay)/1000:.1f} s.')


if __name__=='__main__':
    main()
