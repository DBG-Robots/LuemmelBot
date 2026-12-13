"""Print the assembly tree of a STEP file from its text, without a CAD kernel."""
import re, sys, collections
path = sys.argv[1]
text = open(path, 'r', errors='ignore').read()
ents = {}
for m in re.finditer(r'#(\d+)\s*=\s*(PRODUCT_DEFINITION_FORMATION(?:_WITH_SPECIFIED_SOURCE)?|PRODUCT_DEFINITION|PRODUCT|NEXT_ASSEMBLY_USAGE_OCCURRENCE)\s*\((.*?)\)\s*;', text, re.S):
    ents[int(m[1])] = (m[2], m[3])
def refs(s): return [int(x) for x in re.findall(r'#(\d+)', s)]
def s0(s):
    m = re.findall(r"'([^']*)'", s); return m
pdf = {k: refs(v[1])[0] for k, v in ents.items() if v[0].startswith('PRODUCT_DEFINITION_FORMATION')}
pd = {}
for k, v in ents.items():
    if v[0] == 'PRODUCT_DEFINITION':
        form = [r for r in refs(v[1]) if r in pdf]
        if form: pd[k] = s0(ents[pdf[form[0]]][1])[0]
kids = collections.defaultdict(list); has_parent = set()
for k, v in ents.items():
    if v[0] == 'NEXT_ASSEMBLY_USAGE_OCCURRENCE':
        r = [x for x in refs(v[1]) if x in pd]
        if len(r) >= 2:
            kids[r[0]].append((s0(v[1])[1] if len(s0(v[1]))>1 else '', r[1])); has_parent.add(r[1])
roots = [p for p in pd if p not in has_parent and p in kids]
depth = int(sys.argv[2]) if len(sys.argv) > 2 else 4
def count(p): return 1 + sum(count(c) for _, c in kids[p])
def show(p, d):
    groups = collections.Counter()
    for n, c in kids[p]: groups[c] += 1
    for c, n in groups.items():
        print('  '*d + f"{pd[c]}  x{n}  [{count(c)} nodes]")
        if d + 1 < depth: show(c, d + 1)
for r in roots:
    print(pd[r], count(r)); show(r, 1)
