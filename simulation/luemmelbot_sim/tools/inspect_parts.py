import json, numpy as np, collections
idx = json.load(open('build/parts.json'))
mn = np.array([p['min'] for p in idx]).min(0); mx = np.array([p['max'] for p in idx]).max(0)
print('bbox', mn.round(1), mx.round(1), 'size', (mx-mn).round(1))
print('sample path', idx[0]['path'])
g = collections.defaultdict(lambda: [0,0.0,None,None])
for p in idx:
    k = p['path'][1] if len(p['path'])>1 else p['path'][0]
    g[k][0]+=1; g[k][1]+=p['volume_mm3']
    g[k][2]=np.minimum(g[k][2],p['min']) if g[k][2] is not None else np.array(p['min'])
    g[k][3]=np.maximum(g[k][3],p['max']) if g[k][3] is not None else np.array(p['max'])
for k,v in g.items(): print(f"{k:45s} n={v[0]:5d} vol={v[1]/1000:10.1f}cm3 min={v[2].round(1)} max={v[3].round(1)}")
c = collections.Counter(p['path'][2] if len(p['path'])>2 else '-' for p in idx if len(p['path'])>1 and p['path'][1].startswith('Chassis'))
print(c)
print('--- corners / chassis parts')
for p in idx:
    if len(p['path'])>2 and p['path'][1].startswith('Chassis'):
        print(p['id'], '/'.join(p['path'][2:]), f"V={p['volume_mm3']/1000:.2f}", 'min',np.round(p['min'],1).tolist(),'max',np.round(p['max'],1).tolist(), 'c', None if p['colour'] is None else np.round(p['colour'],2).tolist())
