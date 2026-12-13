import json, numpy as np
idx = json.load(open('build/parts.json')); z = np.load('build/parts.npz')
P = {p['id']: p for p in idx}
V = lambda i: z[f'v{i}'].astype(float)
def circle(xy, tries=4000, tol=0.03, rmin=0.5, rmax=12, seed=1):
    rng = np.random.default_rng(seed); best=(0,None)
    n=len(xy)
    for _ in range(tries):
        a,b,c = xy[rng.choice(n,3,replace=False)]
        A=2*np.array([b-a,c-a]); 
        if abs(np.linalg.det(A))<1e-6: continue
        o=np.linalg.solve(A,[b@b-a@a,c@c-a@a]); r=np.linalg.norm(a-o)
        if not rmin<r<rmax: continue
        s=(abs(np.linalg.norm(xy-o,axis=1)-r)<tol).sum()
        if s>best[0]: best=(s,(o,r))
    return best
for i,name in [(11,'cap bushing'),(14,'rod bushing'),(23,'M3 screw lower'),(0,'shaft upper'),(1,'shaft lower'),(19,'upper outer bolt'),(20,'lower outer bolt'),(18,'upper arm'),(22,'lower arm'),(26,'motor housing')]:
    xy=np.unique(np.round(V(i)[:,:2],3),axis=0)
    s,c=circle(xy); print(f"{name:18s} verts={len(xy):6d} circle hits={s} centre={np.round(c[0],2)} r={c[1]:.2f}")
    if i in(18,22,26):
        for k in range(3):
            m=abs(np.linalg.norm(xy-c[0],axis=1)-c[1])>0.2
            xy=xy[m]
            if len(xy)<10: break
            s,c=circle(xy); print(f"     next circle hits={s} centre={np.round(c[0],2)} r={c[1]:.2f}")
# shock axis via eye centres, parts along axis
s=V(16); c=s.mean(0); u,sv,vt=np.linalg.svd(s-c,full_matrices=False); ax=vt[0]; ax=ax if ax[1]>0 else -ax
print('spring axis',ax.round(4),'tilt deg',np.degrees(np.arctan2(abs(ax[0]),ax[1])).round(2))
t=(s-c)@ax; rad=np.linalg.norm((s-c)-np.outer(t,ax),axis=1)
print('spring axial length',(t.max()-t.min()).round(2),'r min/max',rad.min().round(2),rad.max().round(2), 'volume',P[16]['volume_mm3'])
e1=vt[1];e2=vt[2];ang=np.arctan2((s-c)@e2,(s-c)@e1)
o=np.argsort(t); 
# coils from centreline: bin axial, unwrap mean angle
bins=np.linspace(t.min(),t.max(),400); ids=np.digitize(t,bins)
cang=[np.angle(np.exp(1j*ang[ids==b]).mean()) for b in range(1,400) if (ids==b).sum()>3]
print('coils(unwrap)',abs(np.unwrap(cang)[-1]-np.unwrap(cang)[0])/(2*np.pi))
d=rad.max()-rad.min(); Dm=rad.max()+rad.min()
print('wire d',round(d,3),'mean D',round(Dm,3))
print('coils by volume', P[16]['volume_mm3']/(np.pi*d*d/4*np.pi*Dm))
print('--- along spring axis, origin = spring centroid projected')
for i in (10,11,12,13,14,15,16):
    v=V(i);tt=(v-c)@ax;print(f"{P[i]['path'][-1]:28s} t {tt.min():8.2f} {tt.max():8.2f}  len {tt.max()-tt.min():6.2f}")
print('rod/housing overlap',(V(13)-c).__matmul__(ax).max()-(V(10)-c).__matmul__(ax).min())
print('--- parts near upper eye')
for p in idx:
    mn,mx=np.array(p['min']),np.array(p['max'])
    if (mn[0]<-55 and mx[0]>-75 and mn[1]<80 and mx[1]>62 and mn[2]<246 and mx[2]>238):
        print(p['id'],'/'.join(p['path'][1:]),np.round(mn,1),np.round(mx,1))
