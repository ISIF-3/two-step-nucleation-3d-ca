"""Build the prototype equation poster and the two validation sheets from repository data."""
from pathlib import Path
from io import BytesIO
import csv, json, os, math
import numpy as np
import pymupdf as pdf
import matplotlib as mpl
mpl.use("Agg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch, Circle, PathPatch
from matplotlib.path import Path as Curve
from matplotlib.font_manager import FontProperties
from functools import lru_cache

here=Path(__file__).resolve().parent
model=here.parent
old=model.parent/'wf99'/'board'/'GST225_equation_board_WF99_EN.pdf'
out=model/'results'/'2e972c0b8668'
test=model/'validation'/'summary'
def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
W,H=3540.,7577./3
dark='#142E43';ink='#1D3447';muted='#4C6576';grey='#748B9E';rule='#CFDDE4';white='white'
teal='#007866';sea='#12667A';blue='#1D60A9';violet='#594596';orange='#B44E1A'
mpl.rcParams.update({'mathtext.fontset':'stix','pdf.fonttype':42,'pdf.compression':8,'path.simplify':False})
fontdir=Path(os.environ.get('GST_FONTS','/mnt/c/Windows/Fonts'))
@lru_cache(None)
def font(size,bold):
    f=fontdir/('segoeuib.ttf' if bold else 'segoeui.ttf')
    if f.exists():return FontProperties(fname=str(f),size=size)
    return FontProperties(family='DejaVu Sans',size=size,weight='bold' if bold else 'normal')
def start():
    global fig,ax,ren,labels
    fig=Figure(figsize=(W/72,H/72),dpi=72,facecolor=white)
    ren=FigureCanvasAgg(fig).get_renderer()
    ax=fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0));ax.axis('off');labels=[]
def tx(x,y,s,z=32,c=ink,b=False,ha='center',w=1200,h=95,maths=False):
    if maths:s='$'+s+'$'
    tw,th,_=ren.get_text_width_height_descent(s,font(z,b),ismath=maths)
    z*=min(1,w/max(1,tw),h/max(1,th))
    t=ax.text(x,y,s,ha=ha,va='center',fontproperties=font(z,b),parse_math=maths,color=c,zorder=6)
    labels.append((s,t,z))
def eq(x,y,s,z=40,c=dark,w=1120,h=96):tx(x,y,s,z,c,False,'center',w,h,True)
def line(x,y,u,v,c=rule,lw=2,ls='-',zo=2):
    ax.plot([x,u],[y,v],c=c,lw=lw,ls=ls,solid_capstyle='round',zorder=zo)
def box(x,y,w,h,c,ec='none',lw=1,r=0,zo=1):
    patch=FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',fc=c,ec=ec,lw=lw,zorder=zo) if r else Rectangle((x,y),w,h,fc=c,ec=ec,lw=lw,zorder=zo)
    ax.add_patch(patch)
def dot(x,y,r,c,ec='none',lw=1):ax.add_patch(Circle((x,y),r,fc=c,ec=ec,lw=lw,zorder=4))
def arrow(x,y,u,v,c=dark,lw=3,s=21):ax.add_patch(FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',color=c,lw=lw,mutation_scale=s,zorder=4))
def banner(y,n,title,sub,c):
    box(1360,y,820,118,c,r=17,zo=4)
    tx(1400,y+42,n,30,white,True,'left',62)
    tx(1804,y+42,title,42,white,True,w=663)
    tx(1770,y+88,sub,28,white,w=775)
def branch(y,h,num,side,title,formulas,c,note='',origin=None,idx=0):
    x=62 if not side else W-1227
    end=x+1176 if not side else x-12
    if origin is not None:
        x0=1360 if not side else 2180
        y0=origin+27+idx*13
        points=[(x0,y0),(.45*x0+.55*end,y0),(.65*x0+.35*end,y+32),(end,y+32)]
        ax.add_patch(PathPatch(Curve(points,[1,4,4,4]),fc='none',ec=c,alpha=.73,lw=2.3))
    dot(end,y+32,6,c)
    tx(x+7,y+32,num+('b' if side else 'a'),26,c,True,'left',76)
    tx(x+93,y+32,title,33,c,True,'left',1057)
    line(x+8,y+62,x+1155,y+62,c,1.1)
    height=h-(115 if note else 76)
    step=height/len(formulas)
    for i,s in enumerate(formulas):eq(x+581,y+68+step*(i+.5),s,40,dark,1130,step*.87)
    if note:tx(x+581,y+h-22,note,26,muted,w=1145)
def pair(y,h,n,lt,lf,rt,rf,c,source,j,ln='',rn=''):
    branch(y,h,str(n).zfill(2),0,lt,lf,c,ln,source,j)
    branch(y,h,str(n).zfill(2),1,rt,rf,c,rn,source,j)
def export():
    for s,t,z in labels:
        r=t.get_window_extent(ren)
        if min(r.x0,r.y0)<-1 or r.x1>W+1 or r.y1>H+1:raise ValueError(('out of bounds',s))
        if z<22:print('Check size',round(z,1),s[:90])
    buf=BytesIO();fig.savefig(buf,format='pdf',metadata={'CreationDate':None})
    fig.clear()
    return pdf.open(stream=buf.getvalue(),filetype='pdf')
def thermal():
    start();y=948
    line(63,936,1288,936);line(2252,936,3477,936)
    tx(1770,935,'GST-225    /    SPATIAL KMC',29,blue,True)
    banner(y+24,'03','Thermal history','First passage from the evolving cluster population',blue)
    b=975
    pair(b,256,9,'Continuous heating from amorphous GST',
     [r'T(t)=301.15\,\mathrm{K}+\beta t,\quad T\leq 600\,\mathrm{K}',r'\beta\in\{0.6,\ 1.1,\ 1.6,\ 2.5\}\ \mathrm{K\,s^{-1}}'],
     'Attachment frequencies in A and B',
     [r'f_0(T)=\alpha_A\,24D_A(T)/\lambda_A^2,\quad \alpha_A=5\times10^{-6}',r'g_0(T)=24D_B(T)/\lambda_B^2,\qquad Q=0.5'],blue,b,0,
     'Stepped heating uses the recorded ramp and dwell sequence.',
     'The A-side factor was calibrated to the first cubic peak at 0.6 K/s.')
    b+=256
    pair(b,269,10,'Driving forces and the two atomic volumes',
     [r's_{mo}=\Delta\mu_{AB}/k_BT,\quad s_{cm}=\Delta\mu_{BC}/k_BT',r's_{co}=s_{mo}+s_{cm},\qquad \eta=v_C/v_B',r'x=i+(\eta-1)n_c,\quad n_c=0\ (n=1),\quad n_c=n\ (n>1)'],
     'Formation work in the numerical model',
     [r'w_{1,1}=0,\qquad w_{i,i}=-s_{co}i+\gamma_{co}i^{2/3}\quad(i>1)',r'w_{i,n}=-s_{mo}i-s_{cm}n_c+\gamma_{mo}x^{2/3}+\gamma_{cm}n_c^{2/3}\quad(i>n)'],blue,975,1,'','The AB, AC and BC interfacial energies are specified independently.')
    b+=269
    pair(b,225,11,'First entry beyond the barrier',
     [r'i^*=\mathrm{arg\,max}_i\ w_{i,1},\qquad i_{co}^*=\mathrm{arg\,max}_i\ w_{i,i}',r'i>i^*,\ i>n,\ n\leq n_{\rm core}^*\ (B)\quad i=n>i_{co}^*\ (C)'],
     'Core and bulk barriers',
     [r's_{\rm core}=s_{cm}-(\eta-1)s_{mo},\qquad s_{\rm bulk}=s_{cm}',r'n_r^*=\mathrm{arg\,max}_n[-s_r n+\gamma_{cm}n^{2/3}]'],blue,975,2)
    b+=225
    pair(b,265,12,'Unregistered cluster density',
     [r'Z^u_{1,1}(0)=C_1,\qquad Z^u_{i,n}(0)=0\quad(i>1)',r'\dot{\mathbf{Z}}^{u}=L_U(T)\,\mathbf{Z}^{u}+\mathbf{b}_U(T)'],
     'Carry the distribution through every interval',
     [r'T_{m+1/2}=\frac{1}{2}\left[T(t_m)+T(t_{m+1})\right]',r'\mathbf{Z}^u_{m+1}=\mathcal{P}_{m}\left(\mathbf{Z}^u_m,\,T_{m+1/2},\,\Delta t_m\right)'],blue,975,3,
     'U contains clusters that have yet to cross a registration boundary.',
     'ESDIRK4(3) propagates survivors. Moving thresholds remove new entrants.')
    b+=265
    pair(b,268,13,'First-passage rate into route k',
     [r'J^{(1)}_{A,k}(t)=\sum_{a\in U}\sum_{b\in S_k}Z_a^u(t)\,\nu_{a\to b}(T)',r'k\ \in\ \{B,\ C,\ \mathrm{mixed}\}'],
     'Kinetic crossings and a moving boundary',
     [r'\Delta N_{A,k}=\int_{t_m}^{t_{m+1}}J^{(1)}_{A,k}(t)\,dt+\Delta N^{\rm move}_{A,k}',r'[J^{(1)}]=\mathrm{m^{-3}\,s^{-1}},\qquad [\Delta N]=\mathrm{m^{-3}}'],blue,975,4,
     'Mixed entry requires i > n and a supercritical core. See 08b for net flux.',
     'A crossing supplies a candidate. Its site must still have room.')
    b+=268
    pair(b,247,14,'A new C nucleus in previously formed B',
     [r'w_n-w_1=-s_{cm}(n-1)+\gamma_{cm}(n^{2/3}-1)',r'k_n^+=g_0 n^{2/3},\qquad k_{n+1}^-=k_n^+e^{w_{n+1}-w_n}'],
     'Each B parcel has its own formation time',
     [r'J_{BC}(t\mid t_b)\ ,\qquad t\geq t_b',r'r_{BC}(t)=\sum_b V_{B,b}^{\rm eligible}(t)\,J_{BC}(t\mid t_b)'],blue,975,5,
     'First passage ends at the first size above the bulk barrier.',
     'Only remaining B after handoff is eligible. Existing cores keep their IDs.')
    tx(1770,1177,'Kato heating paths',32,blue,True)
    left=1482;right=2085;top=1240;bot=1493
    for temp in (301.15,450,600):
        yy=bot-(temp-301.15)/(600-301.15)*(bot-top)
        line(left,yy,right,yy)
        tx(left-17,yy,str(round(temp)),24,muted,False,'right')
    for rate,col in zip([.6,1.1,1.6,2.5],[blue,sea,violet,orange]):
        end=left+(right-left)*298.85/rate/500
        line(left,bot,end,top,col,5);dot(end,top,6,col)
        tx(end,top-29,str(rate),24,col,True)
    for time in (0,250,500):tx(left+time/500*(right-left),bot+28,str(time),24,muted)
    line(left,top,left,bot,grey,2);line(left,bot,right,bot,grey,2)
    tx(1770,1567,'Time (s)     /     Temperature (K)     /     Rate (K/s)',25,muted)
    line(1410,1612,2130,1612)
    tx(1770,1665,'Cluster populations retain memory',32,blue,True,w=772)
    for j,x in enumerate([1490,1770,2050]):
        eq(x,1748,rf'\mathbf{{Z}}^u_{{{j}}}',58,blue,180)
        eq(x,1825,rf'T(t_{j})',37,ink,180)
        if j!=2:arrow(x+64,1748,x+211,1748,ink,3,22)
    tx(1770,1903,'Update the rates and carry the remaining clusters forward.',26,muted,w=775)
    line(1410,1950,2130,1950)
    tx(1770,2004,'Two ways to cross the threshold',32,blue,True,w=780)
    for j,xx in enumerate([1450,1835]):
        L=xx;R=xx+254
        arrow(L,2305,L,2093,grey,2,14);arrow(L,2305,R+18,2305,grey,2,14)
        if not j:
            line(L,2182,R,2182,orange,3,'--')
            xy=[(L,2264),(L+70,2264),(L+70,2225),(L+152,2225),(L+152,2138),(R,2138)]
        else:
            line(L,2148,L+152,2148,orange,3,'--');line(L+152,2148,L+152,2240,orange,3,'--');line(L+152,2240,R,2240,orange,3,'--')
            xy=[(L,2191),(R,2191)]
        ax.plot(*zip(*xy),color=blue,lw=4)
        dot(L+152,2182 if not j else 2191,10,white,teal,4)
        tx(L+123,2354,['Atom added','Barrier moves'][j],29,dark,True,w=330)
    for X,C,S in [(1450,blue,'Size'),(1653,orange,'Threshold'),(1938,teal,'Entry')]:
        line(X,2441,X+51,2441,C,4,'--' if C==orange else '-');tx(X+65,2441,S,25,muted,False,'left')
    return export()
def spatial():
    start(); b=39;banner(b,'04','Spatial kinetic Monte Carlo','Fractional occupancy from the moment of registration',violet)
    pair(b,320,15,'Proposals from the amorphous volume',
      [r'\overline{R}_A=|\mathcal{C}_A|\,\Delta x^3\sum_k\overline{J}^{(1)}_{A,k}',r'P(j\ \mathrm{passes})=\phi_{A,j},\quad P(k)=\overline{J}_{A,k}^{(1)}/\sum_l\overline{J}_{A,l}^{(1)}',r'P_{j,\mathrm{move}}=1-\exp(-\phi_{A,j}\Delta x^3\sum_k\Delta N_{A,k}^{\mathrm{move}})'],
      'Proposals from previously formed cubic GST',
      [r'\overline{R}_B=|\mathcal{C}_B|\,\Delta x^3J_{BC}^{\rm max}',r'P(b\mid j)=\phi_{B,b,j},\qquad P_{\rm thin}=J_{BC}(t\mid t_b)/J_{BC}^{\rm max}',r'V_{\rm out}=(i-n_c)v_B+n_cv_C,\qquad V_C=n_cv_C'],violet,39,0,
      'Choose a cell uniformly from the pool. Check its capacity before registration.',
      'An eligible B parcel supplies the new C volume. Reserve the site under one ID.')
    b+=320
    pair(b,361,16,'Connected space for a new atomic layer',
      [r'\omega_j(V)=|\Omega_j\cap \mathrm{sphere}(V)|/\Delta x^3',r'd_j=[\omega_j(V^{\prime})-\omega_j(V)]_+,\qquad a_j=\phi_{\rm accessible,\it j}',r'P_{\rm open}=\sum_j\min(d_j,a_j)\,/\,\sum_j d_j\qquad(\Delta V>0)'],
      'Commit the full increment or restore the previous state',
      [r'\delta_j=\min(a_j,\lambda d_j),\qquad\sum_j\delta_j=\Delta V/\Delta x^3',r'0\leq\delta_j^{\rm return}\leq\phi_{\rm owner,\it j}',r'\phi_{\rm donor,\it j}^{\prime}=\phi_{\rm donor,\it j}-\delta_j,\qquad \phi_{\rm new,\it j}^{\prime}=\phi_{\rm new,\it j}+\delta_j'],violet,39,1,
      'After registration, test each expanding layer once. Recheck blocked directions.',
      'Shrink only the owning nucleus. Restore the age of any returned B parcel.')
    b+=361
    pair(b,360,17,'Growth probability for an isolated nucleus',
      [r'P_r(N;T)=\Pr_N(\tau_M<\tau_1\mid r,T)=S_r(N)/S_r(M)',r'S_r(N)=\sum_{j=1}^{N-1}\rho_{r,j},\qquad \rho_{r,1}=1',r'\rho_{r,j}=\rho_{r,j-1}\,k^-_{r,j}/k^+_{r,j}\qquad (j\geq2)'],
      'Switch the eligible growth channels only',
      [r'H_r(T)=\min\{N\mid N_r^*<N<M,\ P_r(N;T)\geq0.99\}',r'N=i\ (AB,AC),\qquad N=n\ (BC_{\rm core},BC_{\rm bulk})',r'(\Delta V_A,\Delta V_B,\Delta V_C)_{\rm switch}=(0,0,0)'],violet,39,2,
      'Recompute at the current temperature. Contact can reduce actual survival.',
      'For a mixed nucleus, the shell must switch before or with its core.')
    b+=360
    pair(b,356,18,'Spherical Wilson–Frenkel velocity',
      [r'U_r=u_r[1-\exp(-d_r)],\quad \ell_X=(3v_X/4\pi)^{1/3}',r'u_{AB}=\frac{\ell_B f_0}{3}(i/x)^{2/3},\qquad u_{AC}=\frac{\ell_C Q f_0}{3}',r'u_{BC}=\ell_C g_0/3,\qquad [U_r]=\mathrm{m\,s^{-1}}'],
      'Curvature and driving force',
      [r'd_{AB}=s_{mo}-\frac{2\gamma_{mo}}{3x^{1/3}},\qquad d_{AC}=s_{co}-\frac{2\gamma_{co}}{3i^{1/3}}',r'd_{BC}^{\rm bulk}=s_{cm}-\frac{2\gamma_{cm}}{3n^{1/3}}',r'd_{BC}^{\rm core}=d_{BC}^{\rm bulk}-(\eta-1)\frac{2\gamma_{mo}}{3x^{1/3}}'],violet,39,3,
      'The sign of the velocity determines which phase advances.',
      'Core probability fixes outer volume. Core velocity fixes total atom count.')
    b+=356
    pair(b,360,19,'Contacts in a periodic cube',
      [r'r_f=\phi_{\rm advancing,\it f}|U_{r(f)}|/\Delta x',r'\overline{R}_{XY}=7\min(|\mathcal{C}_X|,|\mathcal{C}_Y|)\,m_Xm_Y\,U_{XY}^{\max}/\Delta x',r'\overline{R}=\sum_{\rm active}\nu+\overline{R}_A+\overline{R}_B+\sum_{XY}\overline{R}_{XY}'],
      'One clock for atom hops, births and interface moves',
      [r'\delta t=-\ln(1-u)/\overline{R},\qquad u\sim\mathcal{U}(0,1)',r'P(g)=\overline{R}_g/\overline{R},\qquad t_{\rm next}=\min(t+\delta t,t_{\rm boundary})',r'P_{\rm thin}\leq1,\qquad\Delta t_{\rm rejected}=\delta t'],violet,39,4,
      'Same cell plus six neighbors. m bounds the eligible IDs per cell.',
      'At a thermal boundary update the rates and draw again. Rejections take time.')
    b+=360
    line(64,b+8,3476,b+8);b+=36
    banner(b,'05','From voxels to detection','Kato protocol    /    64³ cells    /    41.18 nm per side',orange)
    pair(b,276,20,'Local phase fractions',
      [r'\phi_{\alpha,j}=V_{\alpha,j}/\Delta x^3,\quad\Delta x=0.64350\ \mathrm{nm}',r'0\leq\phi_{\alpha,j}\leq1,\qquad \phi_{A,j}+\phi_{B,j}+\phi_{C,j}=1'],
      'Whole-sample fractions',
      [r'X_{\alpha}(t)=N_{\mathrm{vox}}^{-1}\sum_j\phi_{\alpha,j}(t)',r'X_A+X_B+X_C=1,\qquad N_{\rm vox}=64^3'],orange,b,0,
      'Count each parcel once, including nuclei undergoing atomic hops.',
      'The host ID and birth time describe a parcel. They add no volume.')
    b+=276
    pair(b,296,21,'First event and first recorded frame',
      [r't_{\alpha}(z)=\inf\{t:X_{\alpha}(t)\geq z\}',r't_{\alpha}^{\rm frame}(z)=\min\{t_j:X_{\alpha}(t_j)\geq z\}',r'T_{\alpha}^{\rm frame}=T(t_{\alpha}^{\rm frame}),\qquad z=0.01'],
      'Compare each seed with the reported XRD peak',
      [r'e_s=T_{\alpha,s}^{\rm frame}-T_{\alpha}^{\rm XRD}',r'\mathrm{MAE}_{\rm det}=\frac{1}{N_{\rm det}}\sum_{s\,\rm detected}|e_s|',r'F_{20}=\frac{1}{S}\sum_{s\,\rm detected}\mathbf{1}\{|e_s|\leq20\ \mathrm{K}\}'],orange,b-276,1,
      'Read every 2 s and at 600 K. The XRD detection fraction is unknown.',
      'Misses count against the tolerance score and have no assigned temperature.')
    tx(1770,214,'A nucleus can share a voxel',34,violet,True,w=790)
    for j in range(3):
        xx=1432+238*j
        for i in range(3):
            for k in range(3):
                x=xx+64*i; y=271+64*k
                box(x,y,61,61,'#DFE8EF')
                if (i,k)==(2,1):box(x,y,61,61,orange)
                a=[0.38,0.95,0.38][j] if i==1 and k==1 else ([0,.37,0][j] if (i,k) in [(1,0),(0,1),(1,2)] else 0)
                if a:box(x,y+61*(1-a),61,61*a,blue,zo=2)
        tx(xx+93,502,['Register','Grow','Shrink'][j],27,dark,True)
    tx(1770,558,'The orange neighbor keeps its volume.',27,muted)
    line(1410,606,2130,606)
    tx(1770,663,'Independent C nucleus at 450 K',32,violet,True,w=775)
    p=rows(here/'P_grow_450K.csv');xx=np.array([int(r['N']) for r in p]);yy=np.array([float(r['BC_bulk']) for r in p])
    q=next(r for r in rows(out/'thermal_inputs.csv') if float(r['T_K'])==450)
    nc=int(q['critical_BC_bulk']);nh=int(q['handoff_BC_bulk'])
    assert int(xx[np.nonzero(yy>=.99)[0][0]])==nh and nc==132
    L=1487;R=2081;t=752;bt=1020
    xf=lambda n:L+(n-50)*(R-L)/215
    yf=lambda q:bt-q*(bt-t)
    for v in (0,.5,1):
        line(L,yf(v),R,yf(v));tx(L-16,yf(v),f'{v:.0%}',25,muted,False,'right')
    line(L,t,L,bt,grey);line(L,bt,R,bt,grey)
    keep=(xx>=50)&(xx<=265);ax.plot(xf(xx[keep]),yf(yy[keep]),c=violet,lw=6)
    for n,c,title in [(nc,blue,'Critical'),(nh,orange,'Handoff')]:
        y=yf(yy[xx==n][0]);line(xf(n),y,xf(n),bt,c,2.5,'--');dot(xf(n),y,9,white,c,4)
        tx(xf(n),bt+36,str(n),29,c,True);tx(xf(n),bt+77,title,27,c,True)
    tx(1770,1158,'Number of atoms in the C nucleus',27,muted)
    line(1410,1205,2130,1205)
    tx(1770,1263,'Next event on the KMC clock',33,violet,True)
    line(1460,1480,2100,1480,muted,3)
    for i,(x,c,title,lab) in enumerate([(1470,dark,'State',r't'),(1668,orange,'Rejected',r't+\delta t_1'),(1890,teal,'Accepted',r't+\delta t_1+\delta t_2'),(2092,blue,'Update',r't_{\rm boundary}')]):
        line(x,1435,x,1520,c,3)
        dot(x,1480,11,c if i!=1 else white,c,3)
        tx(x,1400,title,26,c,True)
        eq(x,1565,lab,32,c,185)
    tx(1770,1664,'A rejected proposal advances only the clock.',27,muted,w=765)
    tx(1770,1712,'The next thermal boundary renews the rates.',27,muted,w=765)
    tx(1770,2060,'Volume-weighted readout',32,orange,True)
    for j,frac in enumerate([(.3,.7,0),(.1,.6,.3),(.5,.3,.2)]):
        x=1421+j*99;y=2112
        for f,c in zip(frac,['#ACBECC',blue,orange]):box(x,y,87,146*f,c);y+=146*f
    arrow(1726,2185,1807,2185)
    x=1831
    for f,c,ch in zip([.3,.533333333,.166666667],['#ACBECC',blue,orange],'ABC'):
        box(x,2132,300*f,106,c)
        tx(x+150*f,2185,ch,29,white if ch!='A' else dark,True);x+=300*f
    tx(1770,2322,'Equal-volume voxels produce one sample average.',26,muted,w=780)
    line(63,2402,3477,2402)
    tx(64,2440,'17   ter Horst & Kashchiev (2003), Eq. 10     ·     18   Wilson–Frenkel kinetics     ·     19   KMC with rejection sampling',27,dark,True,'left',2700)
    tx(64,2487,'A   Amorphous      /      B   Cubic      /      C   Trigonal        ·        GST-225   /   M = 600   /   Spatial WF99',27,muted,False,'left',2600)
    tx(3476,2467,'MODEL     /     03',30,violet,True,'right')
    return export()
def put_image(file,left,top,w,h):
    from PIL import Image
    im=np.asarray(Image.open(file).convert('RGB'))
    height,width=im.shape[:2];scale=min(w/width,h/height)
    ww,hh=width*scale,height*scale
    x=left+(w-ww)*.5;y=top+(h-hh)*.5
    ax.imshow(im,extent=(x,x+ww,y+hh,y),interpolation='none',aspect='auto',zorder=0)
def row_title(y,n,title,color,subtitle):
    line(64,y+119,3476,y+119)
    box(1130,y,1280,104,color,r=15)
    tx(1176,y+50,n,33,white,True,'left')
    tx(1820,y+49,title,43,white,True,w=1105)
    tx(65,y+48,subtitle[0],31,color,True,'left',990)
    tx(3474,y+48,subtitle[1],31,color,True,'right',990)
def heading(title,topic,sub):
    tx(65,72,title,64,dark,True,'left',2650)
    tx(3475,72,topic,38,teal,True,'right',840)
    tx(67,159,sub,37,muted,False,'left',3340)
def foot(n,source):
    line(65,2400,3475,2400)
    tx(65,2459,source,31,muted,False,'left',3020)
    tx(3475,2459,'RESULTS     /     '+n,30,sea,True,'right')
def results():
    start()
    heading('GST-225 during continuous heating','KATO     /     04',
            'Cubic appeared first in all 12 runs. Trigonal reached 1% in 11 runs by 600 K.')
    row_title(224,'06','From nuclei to phase fractions',blue,['A section through a growing nucleus','Three seeds at each heating rate'])
    put_image(out/'nucleus_sections.png',64,382,1646,1004)
    put_image(out/'phase_histories.png',1818,375,1658,1018)
    line(1769,395,1769,1375)
    row_title(1430,'07','Experiment and prediction',sea,['First recorded frame at or above 1%','Independent C nuclei in cubic GST'])
    put_image(test/'kato.png',55,1574,1680,746)
    put_image(out/'trigonal_fates.png',1814,1580,1660,582)
    line(1769,1585,1769,2310)
    tx(2630,2221,'Cubic MAE   8.1 K   (12 detected)        Trigonal MAE   17.0 K   (11 detected)',36,sea,True,w=1655)
    tx(2630,2299,'Within ±20 K     /     Cubic 12 of 12     /     Trigonal 8 of 12     ·     1 undetected',33,muted,w=1645)
    foot('04','Kato et al. (2005), Table 1    ·    Calibration used the 0.6 K/s cubic peak. Crossings in the section use event times. XRD comparisons use 2 s frames.')
    return export()
def compare():
    start()
    heading('How well does the model transfer?','VALIDATION     /     05',
            'With the same input, cubic crossed 1% four 5 K steps before its first reported appearance in all three stepped histories.')
    row_title(232,'08','Stepped heating',blue,['Li (2019) and Luong (2021)','Three runs per protocol'])
    put_image(test/'stepped.png',58,395,2326,908)
    line(2425,413,2425,1288)
    tx(2503,450,'Four of nine holds matched',43,blue,True,'left',955)
    tx(2503,531,'All three seeds met the reported phase condition',33,ink,False,'left',946)
    tx(2503,588,'at the end of the same four Luong holds.',33,ink,False,'left',946)
    tx(2503,717,'508–523 K',55,orange,True,'left')
    tx(2503,796,'First trigonal detection in the model',33,ink,False,'left',952)
    tx(2503,918,'24–45 ms',55,orange,True,'left')
    tx(2503,997,'Time with both cubic and trigonal at or above 1%',33,ink,False,'left',950)
    tx(2503,1133,'At 573 K, the experiment still showed both phases.',33,dark,True,'left',953)
    tx(2503,1193,'The simulation had already converted to trigonal.',33,ink,False,'left',950)
    row_title(1375,'09','Sensitivity and thermal history',teal,['Three limits on interpretation','Matched final temperature and dwell'])
    put_image(test/'sensitivity.png',55,1570,1690,631)
    put_image(test/'history.png',1810,1570,1668,631)
    line(1769,1563,1769,2247)
    tx(909,2296,'The voxel size stayed fixed. A larger box samples a larger physical volume.',32,muted,w=1650)
    tx(2645,2296,'The stepped run had already transformed before the last 300 s began.',32,muted,w=1639)
    foot('05','54 primary trajectories    ·    15 additional isothermal controls for Mio and Wu are reported separately. Actual detection limits and phase fractions remain uncertain.')
    return export()
def verify_curves():
    from dataclasses import replace
    from scipy.constants import electron_volt
    from operator import index
    ns=dict(cfg=json.loads((model/'gst225_parameters.json').read_text()),math=math,
            replace=replace,index=index,electron_volt=electron_volt,__name__='__main__')
    nb=json.loads((model/'GST225_Kato_Spatial_WF99.ipynb').read_text())['cells']
    for j in (4,6,22):
        exec(compile(''.join(nb[j]['source']),f'notebook cell {j}','exec'),ns)
    p,v=ns['evaluate'](450.)
    crit=ns['cuts_by_path'](p);handoff=dict(ns['probability_limits'](p,600,.99))
    q=next(r for r in rows(out/'thermal_inputs.csv') if float(r['T_K'])==450)
    assert ns['cfg']['alpha_A']==5.e-6 and ns['cfg']['solver']['M']==600
    assert np.isclose(p.f0,float(q['f0_s_inv'])) and np.isclose(p.g0,float(q['g0_s_inv']))
    curves={route:ns['growth_probability'](p,route,600) for route in ns['PATHS']}
    for route in curves:
        assert (crit[route],handoff[route])==(int(q['critical_'+route]),int(q['handoff_'+route]))
    with (here/'P_grow_450K.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['N',*curves])
        for n in range(1,601):w.writerow([n,*[a[n] for a in curves.values()]])
    assert sum(int(r['verified']) for r in rows(test/'run_status.csv'))==69
    assert len(rows(test/'step_timing.csv'))==9
    assert sum(int(r['robust'])==3 and r['study']=='Luong2021' for r in rows(test/'external_by_observation.csv'))==4
    assert all(float(r['first_hold_error_K'])==-20 for r in rows(test/'external.csv') if r['criterion']=='first_positive' and float(r['threshold_pct'])==1)
def build():
    verify_curves()
    # Reuse only the two published-theory stages of the repository's original poster.
    src=pdf.open(old)
    assert len(src)==1 and abs(src[0].rect.height-7577)<.001
    src[0].add_redact_annot(pdf.Rect(0,3432,W,7577),fill=(1,1,1))
    src[0].apply_redactions(images=0,graphics=1,text=0)
    t=thermal();s=spatial();r=results();c=compare()
    poster=pdf.open()
    page=poster.new_page(width=W,height=7577)
    page.show_pdf_page(page.rect,src,0)
    page.show_pdf_page(pdf.Rect(0,3432,W,2*H),t,0,clip=pdf.Rect(0,3432-H,W,H))
    page.show_pdf_page(pdf.Rect(0,2*H,W,3*H),s,0)
    assert 'Heating from the initial temperature' not in page.get_text()
    meta={'title':'GST-225  |  Spatial WF99','subject':'Thermal history, cluster registration, spatial kinetics and validation'}
    poster.set_metadata(meta)
    poster.save(here/'GST225_spatial_WF99_poster.pdf',garbage=4,deflate=True)
    full=pdf.open();L=841.88976378;B=595.27559055;gx=(L-W*B/H)/2
    for i in range(5):
        sheet=full.new_page(width=L,height=B)
        if i<3:sheet.show_pdf_page(pdf.Rect(gx,0,L-gx,B),poster,0,clip=pdf.Rect(0,i*H,W,(i+1)*H))
        else:sheet.show_pdf_page(pdf.Rect(gx,0,L-gx,B),r if i==3 else c,0)
    titles=['Formation work and the master equation','First passage with thermal history','Spatial occupancy, growth and readout','Kato ramps and nucleus fates','Stepped heating, volume and sensitivity']
    for stem,k in [('GST225_spatial_WF99_A4_3_borderless',3),('GST225_spatial_WF99_A4_5_with_results',5)]:
        d=pdf.open();d.insert_pdf(full,from_page=0,to_page=k-1)
        d.set_metadata(meta);d.set_toc([[1,title,i+1] for i,title in enumerate(titles[:k])])
        d.xref_set_key(d.pdf_catalog(),'ViewerPreferences','<< /PrintScaling /None /Duplex /Simplex >>')
        d.save(here/(stem+'.pdf'),garbage=4,deflate=True)
    for i,sheet in enumerate(full):
        sheet.get_pixmap(matrix=pdf.Matrix(3,3),alpha=False).save(here/f'sheet-{i+1}.png')
if __name__=='__main__':build()
