"""Tessellate every leaf solid of a STEP assembly, keeping its full assembly path.

Writes one binary .npz holding vertices/faces per leaf plus a JSON index with
the path, volume, bounding box and colour, so later steps need no CAD kernel.
Units in the output are millimetres in the assembly's world frame.
"""
import json, sys, time
import numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorSurf, XCAFDoc_ColorGen
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Quantity import Quantity_Color
from OCP.IFSelect import IFSelect_RetDone

src, out = sys.argv[1], sys.argv[2]
LIN_DEFL, ANG_DEFL = 0.25, 0.6  # mm, rad

t0 = time.time()
doc = TDocStd_Document(TCollection_ExtendedString("XmlXCAF"))
rd = STEPCAFControl_Reader()
rd.SetNameMode(True); rd.SetColorMode(True); rd.SetLayerMode(False)
if rd.ReadFile(src) != IFSelect_RetDone:
    sys.exit("STEP read failed")
rd.Transfer(doc)
print(f"read {time.time() - t0:.0f}s", flush=True)

st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())


def name_of(label):
    attr = TDataStd_Name()
    if label.FindAttribute(TDataStd_Name.GetID_s(), attr):
        return attr.Get().ToExtString()
    return "?"


def colour_of(label, shape):
    col = Quantity_Color()
    candidates = [shape]
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    if ex.More():
        candidates.append(ex.Current())
    for candidate in candidates:
        for kind in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen):
            if ct.GetColor(candidate, kind, col):
                return [col.Red(), col.Green(), col.Blue()]
    return None


leaves = []


def walk(label, loc, path):
    ref = TDF_Label()
    target = label
    if st.IsReference_s(label):
        st.GetReferredShape_s(label, ref)
        target = ref
    here = loc.Multiplied(st.GetLocation_s(label))
    path = path + [name_of(label) if label is not target else name_of(target)]
    comps = TDF_LabelSequence()
    if st.IsAssembly_s(target):
        st.GetComponents_s(target, comps)
        for i in range(1, comps.Length() + 1):
            walk(comps.Value(i), here, path)
    else:
        leaves.append((path, target, here))


roots = TDF_LabelSequence()
st.GetFreeShapes(roots)
for i in range(1, roots.Length() + 1):
    walk(roots.Value(i), TopLoc_Location(), [])
print(f"{len(leaves)} leaves", flush=True)

arrays, index = {}, []
meshed = set()
for n, (path, label, loc) in enumerate(leaves):
    shape = st.GetShape_s(label)
    key = label.Tag()
    if key not in meshed:
        BRepMesh_IncrementalMesh(shape, LIN_DEFL, False, ANG_DEFL, True)
        meshed.add(key)
    trsf = loc.Transformation()
    vs, fs, base = [], [], 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        face = TopoDS.Face_s(ex.Current())
        floc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, floc)
        if tri is not None:
            ft = trsf.Multiplied(floc.Transformation())
            for i in range(1, tri.NbNodes() + 1):
                p = tri.Node(i).Transformed(ft)
                vs.append((p.X(), p.Y(), p.Z()))
            rev = face.Orientation() == TopAbs_REVERSED
            for i in range(1, tri.NbTriangles() + 1):
                a, b, c = tri.Triangle(i).Get()
                fs.append((base + a - 1, base + c - 1, base + b - 1) if rev
                          else (base + a - 1, base + b - 1, base + c - 1))
            base += tri.NbNodes()
        ex.Next()
    if not fs:
        continue
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    v = np.asarray(vs, dtype=np.float32)
    arrays[f"v{n}"] = v
    arrays[f"f{n}"] = np.asarray(fs, dtype=np.int32)
    index.append({"id": n, "path": path, "volume_mm3": abs(props.Mass()),
                  "min": v.min(0).tolist(), "max": v.max(0).tolist(),
                  "colour": colour_of(label, shape)})
    if n % 200 == 0:
        print(f"{n}/{len(leaves)} {time.time() - t0:.0f}s", flush=True)

np.savez(out + ".npz", **arrays)
json.dump(index, open(out + ".json", "w"), indent=0)
print(f"done {len(index)} parts {time.time() - t0:.0f}s", flush=True)
