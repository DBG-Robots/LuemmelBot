import json, numpy as np
idx=json.load(open('build/parts.json')); z=np.load('build/parts.npz')
# anything not in a corner assembly whose xy bbox reaches the inner pivot/eye region, near the corner's z range
print('--- non-corner parts around inner pivots')
for p in idx:
    if any('Whisbone' in s for s in p['path']): continue
    mn,mx=np.array(p['min']),np.array(p['max'])
    if mx[0]>-72 and mn[0]<-58 and mx[1]>0 and mn[1]<80 and mx[2]>100:
        print(p['id'],'/'.join(p['path'][1:])[:70],mn.round(1),mx.round(1),'V',round(p['volume_mm3']/1000,2))
# lower arm inner hole: vertices near x=-65
for i,n in [(18,'upper'),(22,'lower')]:
    v=z[f'v{i}'].astype(float); m=(abs(v[:,0]+65.17)<3)
    print(n,'arm verts near inner end y range',v[m,1].min().round(2),v[m,1].max().round(2),'x max',v[:,0].max().round(2),'zs',np.unique(np.round(v[m,2],0))[:12])
    for yc in (7.53,10,66.03,68.53):
        d=np.hypot(v[:,0]+65.17,v[:,1]-yc); print('  around y',yc,'verts at r~2:',(abs(d-2)<.02).sum())
