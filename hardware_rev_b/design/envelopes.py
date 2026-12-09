"""Dimensioned mechanical interference models, in KiCad's component (+Z) coordinates."""
from circuit import OUT, KEYBOARD_HEIGHT, key_width, matrix
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
models=OUT/"CoTerm.3dshapes"
blocks=[]
def box(x,y,z,w,d,h,color=(.20,.20,.20)):
    blocks.append((x,y,z,w,d,h,color))
def save(name,vrml=True):
    wr=STEPControl_Writer();mesh=["#VRML V2.0 utf8"]
    for x,y,z,w,d,h,color in blocks:
        wr.Transfer(BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,d,h).Shape(),STEPControl_AsIs)
        a,b,c=(v/2.54 for v in (x+w/2,y+d/2,z+h/2))
        r,g,bl=color
        mesh.append(f"Transform {{ translation {a} {b} {c} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {r} {g} {bl} }} }} geometry Box {{ size {w/2.54} {d/2.54} {h/2.54} }} }} ] }}")
    assert wr.Write(str(models/(name+".step")))==IFSelect_RetDone
    if vrml:(models/(name+".wrl")).write_text("\n".join(mesh))
    blocks.clear()
metal=(.68,.69,.68);body=(.12,.13,.14)
# HanRun approval drawing A/6. Pin 1 = (0,0). Mating end faces -Y.
x,y=-3.56,-17.26
box(x,y,0,16,21.2,.4,metal);box(x,y,12.95,16,21.2,.35,metal)
for xx in (x,x+15.65):box(xx,y,.4,.35,21.2,12.55,metal)
box(x+.35,y+12,.4,15.3,9.2,12.55,body)
for xx in (x+.35,x+14.65):box(xx,y,.4,1,12,12.55,body)
for xx,col in [(x+1.4,(.1,.65,.1)),(x+12.5,(.9,.65,.05))]:box(xx,y-.02,.65,2.1,1,1.5,col)
for i in range(8):box(x+4+i*1.02,y+5,8.6,.41,7,.25,(.84,.67,.3))
for i in range(8):box(i*1.27-.22,(2.54 if i%2 else 0)-.22,-1.95,.44,.44,1.95,metal)
save("HR911105A_envelope")
for name,w,d,h in [("DM9051NP",5,5,.90),("TCA8418",4,4,.8),("LTC3119",4,5,.8),("TPS63060",3,3,.8)]:
    box(-w/2,-d/2,.05,w,d,h-.05,body);box(-w*.37,d*.28,h,.32,.32,.012,(.56,.56,.56));save(name)
box(-3.35,-1.35,.05,6.7,2.7,1.45,metal);box(-1.1,-2.4,1.05,1.8,1.2,1.2,body);save("Slide_switch")
# Separate STEP equivalents for the inherited VRML assembly envelopes.
box(7,-80.54,.65,108,60.88,1.6);box(13.715,-80.54,2.25,94.57,60.88,3.55);box(19.24,-77.94,5.8,83.52,55.68,.19)
box(-1.5,-84.55,-3.9,1.9,5.1,2.2)
box(2.57,-134.18,.02,116.86,44.46,KEYBOARD_HEIGHT-.17)
for _,key,_,_,_,_,cx,cy in matrix:
    w=key_width(key)
    box(cx-w/2,-cy-3.5,KEYBOARD_HEIGHT-.15,w,7,.15)
save("Front_assembly_envelope",False)
box(-6.15,-6.875,.02,12.3,13.75,.22);box(-6.485,-6.9,1.22,12.97,13.8,.22)
for xx in [-6.49,6.07]:box(xx,-6.9,.24,.42,13.8,.98)
save("SIM8066",False)
box(-14.95,-3.45,.15,29.9,3.4,4.95);box(-14.95,-.1,.55,29.9,3.4,1.95);box(-14.95,-.1,3.65,29.9,3.4,1.45);save("MiniCard_socket_envelope",False)
