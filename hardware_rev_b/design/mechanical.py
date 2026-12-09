"""Create dimensioned SVG key artwork and lightweight assembly envelope VRML."""
from circuit import *
from PIL import Image,ImageDraw,ImageFont
from html import escape
import math
MODELS=OUT/"CoTerm.3dshapes";MODELS.mkdir(exist_ok=True)
geo=[]
def mesh(color,verts,faces):
    coords=", ".join(f"{x/2.54:.5f} {-y/2.54:.5f} {z/2.54:.5f}" for x,y,z in verts)
    indices=", ".join(" ".join(str(n) for n in reversed(face))+" -1" for face in faces)
    geo.append(f'Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} }} }} geometry IndexedFaceSet {{ solid FALSE coord Coordinate {{ point [ {coords} ] }} coordIndex [ {indices} ] }} }}')
def block(x,y,w,h,bottom,top,color,chamfer=.2):
    verts=[]
    for z,shrink in [(bottom,0),(top-.12,0),(top,.15)]:
        a=w/2-shrink;b=h/2-shrink;r=min(chamfer,a*.5,b*.5)
        for dx,dy in [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]:
            verts.append((x+dx,y+dy,z))
    faces=[tuple(range(8)),tuple(range(16,24))]
    for level in [0,8]:
        for i in range(8):faces.append((level+i,level+(i+1)%8,level+8+(i+1)%8,level+8+i))
    mesh(color,verts,faces)
def legend(s,x,y,z):
    try:f=ImageFont.truetype("consolab.ttf",15)
    except OSError:f=ImageFont.load_default()
    x0,y0,x1,y1=f.getbbox(s);im=Image.new("1",(max(1,x1-x0),max(1,y1-y0)))
    ImageDraw.Draw(im).text((-x0,-y0),s,font=f,fill=1)
    scale=min(1.7/11,6.7/im.width)
    verts=[];faces=[]
    for yy in range(im.height):
        start=None
        for xx in range(im.width+1):
            ink=xx<im.width and im.getpixel((xx,yy))
            if ink and start is None:start=xx
            if not ink and start is not None:
                i=len(verts)
                for px,py in [(start,yy),(xx,yy),(xx,yy+1),(start,yy+1)]:verts.append((x+(px-im.width/2)*scale,y+(py-im.height/2)*scale,z))
                faces.append((i,i+1,i+2,i+3));start=None
    mesh("0.87 0.90 0.85",verts,faces)
def save(name):
    (MODELS/(name+".wrl")).write_text("#VRML V2.0 utf8\n"+"\n".join(geo)+"\n");geo.clear()
# Heights from front PCB surface; these are enclosure / RFQ envelopes.
block(61,50.1,108,60.88,.65,2.25,"0.08 0.12 0.13",.7)
block(61,50.1,94.57,60.88,2.25,5.8,"0.12 0.13 0.14",.55)
block(61,50.1,83.52,55.68,5.78,5.99,"0.035 0.07 0.08",.3)
block(-.55,82,1.9,5.1,-3.9,-1.7,"0.95 0.31 0.06",.4)
(MODELS/"Display_envelope.wrl").write_text("#VRML V2.0 utf8\n"+"\n".join(geo)+"\n")
block(61,111.95,116.86,44.46,.02,KEYBOARD_HEIGHT-.15,"0.11 0.14 0.15",1.3)
for n,key,row,col,er,ec,x,y in matrix:
    cap=key_width(key)
    name={"Grave":"\x60","Minus":"-","Slash":"/","Semi":";","Bksp":"BS","Up":"^","Down":"v","Left":"<","Right":">"}.get(key,key)
    block(x,y,cap,7,KEYBOARD_HEIGHT-.16,KEYBOARD_HEIGHT,"0.14 0.18 0.19",.65)
    legend(name,x,y,KEYBOARD_HEIGHT+.001)
from keyboard_svg import write
write()
save("Front_assembly_envelope")
# SIM8066 shell envelope: open card mouth, 1.44 mm profile.
block(0,0,12.3,13.75,.02,.24,"0.14 0.13 0.14")
block(0,0,12.97,13.8,1.22,1.44,"0.64 0.66 0.64")
for x in (-6.28,6.28):block(x,0,.42,13.8,.20,1.4,"0.58 0.60 0.59")
save("SIM8066")
# Unpopulated Mini Card connector, approximate mating envelope. The upper
# and lower beams leave the card opening visible with the radio omitted.
body="0.15 0.16 0.18"
block(0,1.75,29.9,3.4,.15,5.1,body,.35)
block(0,-1.6,29.9,3.4,.55,2.5,body,.30)
block(0,-1.6,29.9,3.4,3.65,5.1,body,.30)
for x in (-14.5,14.5):
    block(x,-1.6,.95,4.0,.25,5.1,body)
for x in [i*.8-11.8 for i in range(30) if i not in (8,9,10,11)]:
    for y in (-3.8,3.8):block(x,y,.40,1.6,.06,.47,"0.69 0.63 0.45",.06)
save("MiniCard_socket_envelope")
folder=OUT/"CoTerm.pretty"
model='(model "\u0024{KIPRJMOD}/CoTerm.3dshapes/Front_assembly_envelope.wrl" (offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))'
(folder/"Front_assembly_envelope.kicad_mod").write_text('(footprint "Front_assembly_envelope" (version 20260206)(generator pcbnew)(layer "F.Cu")(attr board_only exclude_from_pos_files exclude_from_bom allow_missing_courtyard)'+model+')')


