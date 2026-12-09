"""Generate Rev B enclosure, using PCB-front XY and front-copper Z=0 in mm."""
import csv
import json
import re
import struct
from dataclasses import dataclass
from itertools import combinations

import numpy as np
import trimesh
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf

from circuit import DOME_ARRAY_HEIGHT, KEYBOARD_HEIGHT, ROOT, key_width, matrix, parts
from enclosure_drawing import draw

DEST = ROOT / "exports/enclosure"
PARAMS = json.loads((ROOT / "mechanical_cad/enclosure.json").read_text(encoding="utf8"))
PREFIX = "CoTerm-1_RevB_"


def box(x1, y1, z1, x2, y2, z2):
    return BRepPrimAPI_MakeBox(gp_Pnt(x1, y1, z1), gp_Pnt(x2, y2, z2)).Shape()


def cylinder(x, y, z, radius, height):
    axis = gp_Ax2(gp_Pnt(x, y, z), gp_Dir(0, 0, 1))
    return BRepPrimAPI_MakeCylinder(axis, radius, height).Shape()


def fuse(shape, *others):
    for other in others:
        shape = BRepAlgoAPI_Fuse(shape, other).Shape()
    return shape


def cut(shape, *tools):
    for tool in tools:
        shape = BRepAlgoAPI_Cut(shape, tool).Shape()
    return shape


def common(a, b):
    return BRepAlgoAPI_Common(a, b).Shape()


def rounded(bounds, z1, z2, radius):
    x1, y1, x2, y2 = bounds
    r = radius
    h = z2 - z1
    return fuse(box(x1 + r, y1, z1, x2 - r, y2, z2),
                box(x1, y1 + r, z1, x2, y2 - r, z2),
                *(cylinder(x, y, z1, r, h)
                  for x in (x1 + r, x2 - r) for y in (y1 + r, y2 - r)))


def side_slot(y, z, width, height, radius, x1=-5, x2=3):
    # Cyclic rotation maps the local XY opening to YZ, with extrusion along X.
    shape = rounded((y-width/2, z-height/2, y+width/2, z+height/2),
                    x1, x2, radius)
    transform = gp_Trsf()
    transform.SetValues(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0)
    return BRepBuilderAPI_Transform(shape, transform, True).Shape()


def inset(bounds, margin):
    x1, y1, x2, y2 = bounds
    return x1+margin, y1+margin, x2-margin, y2-margin


def centered(x, y, w, h):
    return x-w/2, y-h/2, x+w/2, y+h/2


def clip_y(shape, y1, y2):
    return common(shape, box(-10, y1, -30, 135, y2, 12))


def compound(shapes):
    builder, result = BRep_Builder(), TopoDS_Compound()
    builder.MakeCompound(result)
    for shape in shapes:
        builder.Add(result, shape)
    return result


def volume(shape):
    info = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, info)
    return info.Mass()


def bounds(shape):
    result = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, result, False, False)
    return np.asarray([result.CornerMin().Coord(),result.CornerMax().Coord()])


def count_solids(shape):
    solids = TopExp_Explorer(shape, TopAbs_SOLID)
    count = 0
    while solids.More():
        count += 1
        solids.Next()
    return count


@dataclass(frozen=True)
class Model:
    shape: object
    color: tuple
    transparency: float = 0.0


def placement():
    file = ROOT / "exports/placement.csv"
    with file.open(encoding="utf-8-sig", newline="") as stream:
        rows = {row["Ref"]: row for row in csv.DictReader(stream)}
    contract = {p.ref: p for p in parts}
    refs = (*PARAMS["port_cutouts"], "J5", "J6", "BT1")
    placements = {}
    for ref in refs:
        row, part = rows[ref], contract[ref]
        p = (float(row["PosX"]), -float(row["PosY"]))
        assert np.allclose(p, part.pos, atol=.001), (ref, p, part.pos)
        assert row["Side"] == "bottom" and float(row["Rot"]) % 360 == part.rot % 360, ref
        placements[ref] = p
    return placements


def build(placements):
    pa = PARAMS
    width, depth, radius = pa["shell"]
    bw, bh, thickness = pa["board"]
    ox, oy = (width-bw)/2, (depth-bh)/2
    outline = (-ox, -oy, bw+ox, bh+oy)
    wall = pa["wall"]
    inside = inset(outline, wall)
    lower_front, upper_front = pa["lower_front_z"], pa["upper_front_z"]
    lower_back, upper_back = pa["lower_back_z"], pa["upper_back_z"]
    split, transition, skin = pa["split_z"], pa["grip_transition_y"], pa["rear_skin"]
    window = centered(*pa["display_center"], *pa["display_window"])
    screen_cavity = centered(*pa["display_center"], pa["display_module"][0]+.55,
                             pa["display_module"][1]+.55)
    screen_top = pa["display_module"][2]
    assert upper_front-screen_top>=.40, "Leave at least 0.40 mm for the bezel lip"
    assert lower_front>=KEYBOARD_HEIGHT+.09, "Keyboard emboss must fit within the pocket"
    keyboard = tuple(pa["keyboard_pocket"])
    aperture = tuple(pa["service_opening"])
    port_centers = {}
    port_tools = {}
    for ref, cfg in pa["port_cutouts"].items():
        px, py = placements[ref]
        py += cfg["dy"]
        if cfg["axis"] == "left":
            pz = cfg["z"]
            port_centers[ref] = (outline[0], py, pz)
            port_tools[ref] = side_slot(py, pz, cfg["width"], cfg["height"], cfg["radius"])
        else:
            px += cfg["dx"]
            port_centers[ref] = (px, py, upper_front)
            port_tools[ref] = cylinder(px, py, -.1, cfg["diameter"]/2, upper_front+.3)

    # Top window is stepped underneath for the display module and has a flush lip.
    front_blank = fuse(rounded(outline, split+pa["seam_clearance"], lower_front, radius),
                       clip_y(rounded(outline, lower_front-.06, upper_front, radius),
                              -10, transition))
    front = cut(front_blank,
                rounded(inside, split-.05, .04, radius-wall),
                rounded(window, -.1, upper_front+.1, 1.05),
                rounded(screen_cavity, -.1, screen_top+.03, 1.8),
                rounded(keyboard, -.10, lower_front+.1, 1.4))
    for x, y in pa["mounts"]:
        # Bosses terminate just above the PCB front and accept M2.5 heat-set inserts.
        boss_top = upper_front-.12 if y<transition else lower_front-.08
        boss = cut(cylinder(x, y, .03, 2.60, boss_top-.03),
                   cylinder(x, y, -.01, 1.60, boss_top-.28))
        front = fuse(front, boss)
    groove = cut(rounded(inset(outline,.53),split-.08,split+.66,radius-.53),
                 rounded(inset(outline,1.33),split-.18,split+.77,radius-1.33))
    front = cut(front, groove, *port_tools.values())

    # The stepped external profile and its inner cavity share a single shoulder.
    rear_blank = fuse(rounded(outline, lower_back, split, radius),
                      clip_y(rounded(outline, upper_back, lower_back+.06, radius),
                             -10, transition))
    rear_raw = cut(rear_blank,
                   rounded(inside, lower_back+skin, split+.1, radius-wall),
                   clip_y(rounded(inside, upper_back+skin, lower_back+skin+.02, radius-wall),
                          -10, transition-wall))
    # Cut the door as part of the same outer skin so both sides of the step agree.
    door = common(rear_raw, rounded(inset(aperture,.28), -24, -13.0, 3.7))
    rear = cut(rear_raw, rounded(aperture, -24, -12.9, 4.0))
    def seating_ledge(z):
        outer = inset(aperture,-.75)
        shoulder = cut(rounded(outer,z+.05,z+.95,4.75),
                       rounded(inset(aperture,1.05),z-.14,z+1.10,3.05))
        root = cut(rounded(outer,z-.26,z+.15,4.75),
                   rounded(inset(aperture,-.06),z-.34,z+.21,4.06))
        return fuse(root,shoulder)
    ledge = seating_ledge(lower_back+skin)
    upper_ledge = seating_ledge(upper_back+skin)
    rear = fuse(rear, clip_y(ledge, transition+1.5, 150),
                clip_y(upper_ledge, -10, transition-wall-1.50))
    for x,y in pa["door_screws"]:
        z = upper_back if y<transition else lower_back
        support = cut(cylinder(x, y, z+skin+.04, 3.15, 4.3),
                      cylinder(x, y, z+skin-.08, 1.07, 4.7))
        attachment = box(x-5, y-1.5, z+skin+.1, x+5, y+1.5, z+skin+1.9)
        # Upper attachments join the y edge of the aperture. Lower attachments
        # join the bottom edge and avoid the modem standoffs.
        y0,y1 = (aperture[1]-1, y) if y<transition else (y,aperture[3]+1)
        strap = box(x-1.8,y0,z+skin+.12,x+1.8,y1,z+skin+1.9)
        drill = cylinder(x, y, z+skin-.08, 1.07, 4.8)
        retainer_clearance = cylinder(x,y,z+skin-.08,1.95,.46)
        rear = fuse(rear, cut(fuse(support, attachment, strap), drill,retainer_clearance))
        sink_axis = gp_Ax2(gp_Pnt(x,y,z-.05),gp_Dir(0,0,1))
        sink = BRepPrimAPI_MakeCone(sink_axis, 2.52, 1.36, 1.16).Shape()
        door = cut(door, cylinder(x,y,z-.1,1.36,skin+.3), sink)

    # The lip nests above the rear split, outside the 122 x 143 board outline.
    # Keyed arcs stop at the CAD split near the USB and other left-side ports.
    lip_outer = rounded(inset(outline,.66), split-.08, split+.54, radius-.66)
    lip_inner = rounded(inset(outline,1.20), split-.20, split+.67, radius-1.20)
    rear = cut(fuse(rear,cut(lip_outer,lip_inner)), *port_tools.values())

    # The PET web and emboss are one solid. Dome cups are separate stamped solids.
    web = rounded(inset(keyboard,.22), DOME_ARRAY_HEIGHT, KEYBOARD_HEIGHT-.15, 1.18)
    emboss, domes = [], []
    for _,key,_,_,_,_,x,y in matrix:
        emboss.append(rounded(centered(x,y,key_width(key),7.0),
                              KEYBOARD_HEIGHT-.19,KEYBOARD_HEIGHT,.65))
        # Axisymmetric stamped-dome envelope with a small flat crown. The 0.25 mm
        # rise and 5 mm diameter set clearance. Leg detail is supplier-specific.
        outer = gp_Ax2(gp_Pnt(x,y,.05),gp_Dir(0,0,1))
        inner = gp_Ax2(gp_Pnt(x,y,.04),gp_Dir(0,0,1))
        dome = cut(BRepPrimAPI_MakeCone(outer,2.50,.54,.25).Shape(),
                   BRepPrimAPI_MakeCone(inner,2.42,.35,.20).Shape())
        domes.append(dome)
    overlay = compound([fuse(web, *emboss), *domes])

    _,py,pz = port_centers["SW58"]
    actuator = fuse(side_slot(py,pz,4.85,2.20,.47,-3.35,-1.0),
                    side_slot(py,pz,6.25,3.20,.60,-1.0,-.64),
                    side_slot(py,pz,2.20,1.10,.27,-.64,-.38))
    models = {
        "Front_Shell": Model(front,(.16,.22,.24)),
        "Dome_Keyboard_Overlay": Model(overlay,(.10,.14,.15)),
        "Rear_Chassis": Model(rear,(.18,.23,.24)),
        "Service_Door": Model(door,(.20,.24,.26),.46),
        "PTT_Actuator": Model(actuator,(1.0,.31,.075)),
    }
    for name,model in models.items():
        assert count_solids(model.shape)==(len(matrix)+1 if name=="Dome_Keyboard_Overlay" else 1), name
    # The port center and a surrounding functional clearance rod must traverse
    # the assembled chassis without hitting solid material.
    for ref,(x,y,z) in port_centers.items():
        if ref=="MK1":
            gauge=cylinder(x,y,0,.45,upper_front+.02)
        else:
            gauge=side_slot(y,z,.65,.65,.22,x-.3,x+2.05)
        assert abs(volume(common(front,gauge)))<1e-5, (ref,"front blocked")
        assert abs(volume(common(rear,gauge)))<1e-5, (ref,"rear blocked")
    return models, port_centers


def write_vrml(target, meshes):
    chunks = ["#VRML V2.0 utf8", "WorldInfo { title \"CoTerm-1 Rev B enclosure, millimeters\" }"]
    for mesh, model in meshes:
        coords = ",\n".join(" ".join(f"{v:.6f}" for v in p) for p in mesh.vertices)
        faces = ",\n".join(f"{i} {j} {k} -1" for i,j,k in mesh.faces)
        color = " ".join(map(str,model.color))
        chunks.append(f"Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} "
                      f"transparency {model.transparency} }} }} geometry IndexedFaceSet {{ "
                      f"coord Coordinate {{ point [ {coords} ] }} coordIndex [ {faces} ] }} }}")
    target.write_text("\n".join(chunks)+"\n",encoding="utf8")


def export(name, model):
    target = DEST / (PREFIX+name)
    shape = model.shape
    assert BRepCheck_Analyzer(shape).IsValid(), (name,"invalid B-rep")
    nsolid = count_solids(shape)
    assert nsolid > 0
    step = target.with_suffix(".step")
    writer = STEPControl_Writer()
    assert writer.Transfer(shape,STEPControl_AsIs)==IFSelect_RetDone
    assert writer.Write(str(step))==IFSelect_RetDone
    # STEP requires a timestamp field. Fix it so an identical rebuild has a
    # stable exchange file as well as stable geometry.
    payload = step.read_bytes()
    step.write_bytes(re.sub(rb"(FILE_NAME\('[^']*',)'[^']*'",rb"\1'2026-12-09T00:00:00'",
                            payload,count=1))
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(step))==IFSelect_RetDone and reader.TransferRoots()>0
    loaded = reader.OneShape()
    assert BRepCheck_Analyzer(loaded).IsValid() and count_solids(loaded)==nsolid
    assert np.allclose(bounds(shape),bounds(loaded),atol=.002)
    assert abs(volume(shape)-volume(loaded))<.005
    BRepMesh_IncrementalMesh(shape,.026,False,.21,False)
    stl = target.with_suffix(".stl")
    stl_writer = StlAPI_Writer()
    stl_writer.ASCIIMode = False
    assert stl_writer.Write(shape,str(stl))
    mesh = trimesh.load_mesh(stl, process=True)
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0, name
    assert np.allclose(mesh.bounds,bounds(shape),atol=.04), (name,mesh.bounds,bounds(shape))
    with stl.open("rb") as stream:
        stream.seek(80)
        triangles = struct.unpack("<I",stream.read(4))[0]
    assert stl.stat().st_size==84+50*triangles
    verdict = dict(solids=nsolid, triangles=triangles, bounds_mm=bounds(shape).round(4).tolist(),
                   stl_mm3=round(mesh.volume,3), step_mm3=round(volume(loaded),3),
                   watertight=True, manifold=True, step_valid=True)
    return mesh, verdict


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    positions = placement()
    models, centers = build(positions)
    interference = {}
    for a,b in combinations(models,2):
        overlap = volume(common(models[a].shape,models[b].shape))
        interference[f"{a} / {b}"]=round(overlap,5)
    assert max(interference.values())<.01,interference
    findings, meshes = {}, {}
    for name,model in models.items():
        mesh, findings[name] = export(name,model)
        meshes[name] = mesh
        write_vrml(DEST/(PREFIX+name+".wrl"),[(mesh,model)])
    assembly=Model(compound([m.shape for m in models.values()]),(.16,.22,.24))
    _,findings["Full_Enclosure_Assembly"]=export("Full_Enclosure_Assembly",assembly)
    write_vrml(DEST/(PREFIX+"Full_Enclosure_Assembly.wrl"),
               [(meshes[n],m) for n,m in models.items()])
    span = np.ptp(bounds(models["Front_Shell"].shape),axis=0)
    assert np.allclose(span[:2],PARAMS["shell"][:2],atol=.001), span
    draw(DEST,PARAMS,centers,positions)
    report = dict(models=findings, port_centers_mm=centers, placement_verified=positions,
                  solid_overlap_mm3=interference)
    (DEST/"enclosure_validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
