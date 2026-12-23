"""Readout adapter. Hazards, spatial exchange and random draws are unchanged."""
def make_engine(kernel):
    # A plateau has no inverse temperature clock. Use the same T(t) knots for
    # reporting and for the independent C critical boundary at a proposed time.
    s=kernel.replace('T0+rate*now','thermal(now)').replace('T0+rate*t','thermal(t)')
    assert 'T0+rate' not in s
    extra=r"""
 double thermal(double t) const {
    auto j=clamp(int(upper_bound(tt.begin(),tt.end(),t)-tt.begin())-1,0,knots-2);
    double u=clamp((t-tt[j])/(tt[j+1]-tt[j]),0.,1.);
    return temp[j]+u*(temp[j+1]-temp[j]);
 }
 ofstream edges;
 int lastMasks[3]={1,1,1};
 void transitions(){
    // Save all threshold changes, even if two occur within one stored frame.
    double x=double(B/L),y=double(C/L),z=double(1-(B+C)/L);
    constexpr double qs[3]={.001,.01,.05};
    for(int j=0;j<3;++j){
       double q=qs[j];int mask=(z>=q)+2*(x>=q)+4*(y>=q);
       if(mask==lastMasks[j])continue;
       edges<<now<<','<<thermal(now)<<','<<q<<','<<mask<<','<<z<<','<<x<<','<<y<<'\n';
       lastMasks[j]=mask;
    }
 }
"""
    s=s.replace(' void crossings(){',extra+'\n void crossings(){\n   transitions();')
    s=s.replace('   output(frames,','   output(edges,".edges.csv","time_s,T_K,threshold,mask,A,B,C");\n   output(frames,')
    assert s.count('thermal(now)')==5 and s.count('thermal(t)')==1
    return s
