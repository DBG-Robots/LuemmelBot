import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
idx=json.load(open('build/parts.json')); z=np.load('build/parts.npz')
def draw(ax,zmin,zmax,xlim,ylim):
    items=[]
    for p in idx:
        mn,mx=p['min'],p['max']
        if mx[2]<zmin or mn[2]>zmax or mx[0]<xlim[0] or mn[0]>xlim[1]: continue
        v=z[f"v{p['id']}"];f=z[f"f{p['id']}"]
        c=np.array(p['colour'] if p['colour'] else [.2,.2,.2])
        tri=v[f]; keep=(tri[:,:,2].max(1)>=zmin)&(tri[:,:,2].min(1)<=zmax)
        tri=tri[keep]
        if not len(tri): continue
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        shade=.35+.65*np.abs(n[:,2])[:,None]
        order=np.argsort(tri[:,:,2].mean(1))
        ax.add_collection(PolyCollection(tri[order][:,:,:2],facecolors=np.clip(c*shade[order],0,1),edgecolors='none',alpha=.85))
    ax.set_xlim(*xlim);ax.set_ylim(*ylim);ax.set_aspect('equal');ax.grid(alpha=.3)
    for (x,y,l,col) in [(-65.16,68.53,'shaft U','c'),(-65.16,10,'shaft L','c'),(-65.17,66.03,'arm hole U','y'),(-125.17,66.03,'outer U','y'),(-125.17,7.53,'outer L','y'),(-86.17,7.56,'eye L','m'),(-65.32,74.43,'eye U','m')]:
        ax.plot(x,y,'+',color=col,ms=12);ax.annotate(l,(x,y),color=col,fontsize=8,xytext=(4,4),textcoords='offset points')
fig,ax=plt.subplots(1,2,figsize=(18,8),facecolor='w')
draw(ax[0],236,250,(-140,-40),(-10,90));ax[0].set_title('slice through shock z 236-250')
draw(ax[1],170,260,(-180,-40),(-30,100));ax[1].set_title('whole corner z 170-260')
plt.tight_layout();plt.savefig('build/corner.png',dpi=80)
