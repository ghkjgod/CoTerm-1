"""Dimensioned front, rear, left and section A-A drawing from the CAD datums."""
from html import escape
import resvg_py

from circuit import DOME_ARRAY_HEIGHT, KEYBOARD_HEIGHT, key_width, matrix


def draw(dest, p, ports, placements):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="905" '
           'viewBox="0 0 1180 905"><rect width="1180" height="905" fill="#fafbfc"/>'
           '<style>text{font:13px Segoe UI,Arial,sans-serif;fill:#182b36}'
           '.title{font-weight:700;font-size:24px}.sub{font-size:14px;font-weight:700}'
           '.fine{font-size:11px}.dim{fill:#125477}.note{fill:#536873}'
           '</style>']

    def label(x,y,s,cls="",anchor="start"):
        svg.append(f'<text x="{x:.2f}" y="{y:.2f}" class="{cls}" text-anchor="{anchor}">{escape(s)}</text>')

    def rect(x,y,w,h,r=0,fill="none",stroke="#283d4a",dash=""):
        svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" '
                   f'fill="{fill}" stroke="{stroke}" stroke-width="1.2" stroke-dasharray="{dash}"/>')

    def line(x1,y1,x2,y2,col="#125477",dash=""):
        svg.append(f'<path d="M {x1:.2f} {y1:.2f} L {x2:.2f} {y2:.2f}" stroke="{col}" '
                   f'stroke-width="1" stroke-dasharray="{dash}"/>')

    def circle(x,y,r,fill="none"):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="#425763" stroke-width="1"/>')

    def dim(x1,y1,x2,y2,s,horiz=True):
        line(x1,y1,x2,y2)
        if horiz:
            for x,y in [(x1,y1),(x2,y2)]:
                line(x-3,y+4,x+3,y-4)
            label((x1+x2)/2,y1-5,s,"fine dim","middle")
        else:
            for x,y in [(x1,y1),(x2,y2)]:
                line(x-4,y+3,x+4,y-3)
            label(x1-7,(y1+y2)/2,s,"fine dim","end")

    scale=2.75
    W,H,R=p["shell"]
    label(32,40,"CoTerm-1 Rev B enclosure","title")
    label(32,65,"Engineering layout   /   All dimensions in mm   /   PCB front copper Z = 0","note")
    for ox,oy,rear in [(90,115,False),(515,115,True)]:
        name="REAR • VIEWED FROM REAR" if rear else "FRONT • PCB XY"
        label(ox,oy-33,name,"sub")
        def point(x,y):
            return (ox+((122-x) if rear else x)*scale,oy+y*scale)
        def mapped_box(bounds,r=0,fill="none",stroke="#283d4a",dash=""):
            x0,y0,x1,y1=bounds
            a,b=point(x0,y0);c,d=point(x1,y1)
            rect(min(a,c),b,abs(c-a),d-b,r*scale,fill,stroke,dash)
        mapped_box((-3,-3,125,146),R,"#e5edf0")
        mapped_box((0,0,122,143),0,"none","#79909b","4 3")
        if not rear:
            line(*point(120,3),*point(125,-9))
            label(*point(125.5,-10),f"R{R:g}","fine dim")
        for x,y in p["mounts"]:
            px,py=point(x,y)
            circle(px,py,3.6,"#fafbfc")
            line(px-6,py,px+6,py,"#79909b")
            line(px,py-6,px,py+6,"#79909b")
        if rear:
            mapped_box(p["service_opening"],4,"#abbcc5")
            for x,y in p["door_screws"]:
                circle(*point(x,y),6,"#dfe9ee")
                circle(*point(x,y),3)
            bt_x,bt_y=placements["BT1"]
            for bounds,s in [((bt_x-9.8,bt_y-39,bt_x+9.8,bt_y+39),"18650"),
                             ((13,93,43,137.5),"Mini-PCIe"),((51.15,111.45,65.35,127.5),"Nano-SIM")]:
                mapped_box(bounds,1,"none","#3a6171","4 3")
                x0,y0,x1,y1=bounds
                px,py=point((x0+x1)/2,(y0+y1)/2)
                label(px,py,s,"fine","middle")
        else:
            x,y=p["display_center"]; w,h=p["display_window"]
            mapped_box((x-w/2,y-h/2,x+w/2,y+h/2),1.05,"#2b434e")
            label(*point(61,16),f"{w:.2f} × {h:.2f} display aperture","fine","middle")
            mapped_box(p["keyboard_pocket"],1.4,"#c6d7dd")
            for _,key,_,_,_,_,x,y in matrix:
                w=key_width(key)
                mapped_box((x-w/2,y-3.5,x+w/2,y+3.5),.65,"#f0f4f6")
                circle(*point(x,y),1.25)
            label(*point(61,142),"18.0 spacebar • 55 centers per PCB","fine","middle")
            circle(*point(*ports["MK1"][:2]),2.2,"#fff")
        px1,py1=point(-3,146);px2,py2=point(125,146)
        for px in (px1,px2):
            line(px,py1,px,py1+28,"#79909b")
        dim(min(px1,px2),py1+23,max(px1,px2),py1+23,f"{W:.2f}")
        lx=min(px1,px2)-12
        line(lx,oy-3*scale,lx+12,oy-3*scale,"#79909b")
        line(lx,py1,lx+12,py1,"#79909b")
        dim(lx,oy-3*scale,lx,py1,f"{H:.2f}",False)
        ax,ay=point(104,0);bx,by=point(104,143)
        line(ax,ay,bx,by,"#135879","5 4")
        label(ax,ay-9,"A","fine dim","middle")
        label(bx,by+13,"A","fine dim","middle")

    sx,sy=893,115
    label(sx,sy-33,"LEFT I/O • FROM −X","sub")
    zscale=5.25
    def side(y,z):
        return sx+(z-p["upper_back_z"])*zscale,sy+y*scale
    def profile(project):
        y,z=p["grip_transition_y"],p["split_z"]
        u=p["upper_front_z"];l=p["lower_front_z"]
        ub=p["upper_back_z"];lb=p["lower_back_z"]
        path=[(-3,u),(y,u),(y,l),(146,l),(146,lb),(y,lb),(y,ub),(-3,ub),(-3,u)]
        xy=[project(y,z) for y,z in path]
        svg.append('<polygon points="'+' '.join(f"{a:.2f},{b:.2f}" for a,b in xy)
                   +'" fill="#d7e3e7" stroke="#314650" stroke-width="1.25"/>')
    profile(side)
    line(*side(-3,p["split_z"]),*side(146,p["split_z"]),"#566e78","4 3")
    for ref,(_,y,z) in ports.items():
        if ref=="MK1":
            continue
        config=p["port_cutouts"][ref]
        w,h=config["width"],config["height"]
        a,b=side(y-w/2,z-h/2)
        rect(a,b,h*zscale,w*scale,min(w,h)*.7,"#fafbfc")
        px,py=side(y,z)
        line(px,py,sx+150,py)
        label(sx+157,py+4,ref,"fine dim")
    for ref,s in [("J9","RJ45"),("J3","USB-C"),("J4","microSD"),
                  ("SW58","PTT"),("SW60","Power"),("MK1","Acoustic")]:
        x,y,z=ports[ref]
        row=["J9","J3","J4","SW58","SW60","MK1"].index(ref)
        cutout=p["port_cutouts"][ref]
        aperture=(f'Ø{cutout["diameter"]:g}' if ref=="MK1" else
                  f'{cutout["width"]:g}×{cutout["height"]:g}')
        label(847,562+18*row,f"{ref} {s}   {aperture}   ({x:.2f}, {y:.2f}, {z:.2f})","fine")

    label(32,578,"SECTION A–A • THROUGH X = 104","sub")
    label(32,605,"PCB 1.60  /  18650 bay 19.60  /  RJ45 body 13.30  /  back skin 1.45","note")
    x0,z0=91,693
    def section(y,z):
        return x0+y*4.40,z0-z*5.15
    def stack_box(y1,y2,z1,z2,fill,stroke="#425763",r=0):
        a,b=section(y1,z2)
        c,d=section(y2,z1)
        rect(a,b,c-a,d-b,r,fill,stroke)
    profile(section)
    transition=p["grip_transition_y"]
    back_skin=p["rear_skin"]
    stack_box(-1.2,transition-1.8,p["upper_back_z"]+back_skin,-1.6,"#fafbfc","#8fa3ac")
    stack_box(transition-1.8,144.2,p["lower_back_z"]+back_skin,-1.6,"#fafbfc","#8fa3ac")
    _,display_y=p["display_center"]
    depth,stack=p["display_module"][1:]
    stack_box(display_y-depth/2,display_y+depth/2,.42,stack,"#9aabb3",r=2)
    _,cell_y=placements["BT1"]
    stack_box(cell_y-32.5,cell_y+32.5,-21.05,-2.45,"#c1cdd3",r=6)
    stack_box(0,143,-1.6,0,"#78a1a7","#367280")
    label(*section(49,-11),"18650 cell in bay","fine","middle")
    label(*section(100,-12),"Lower component cavity","fine","middle")
    line(*section(0,0),*section(143,0),"#367280")
    line(*section(0,-1.6),*section(143,-1.6),"#367280")
    for yy,top,bottom,s in [(31,p["upper_front_z"],p["upper_back_z"],"26.95 BATTERY"),
                            (134,p["lower_front_z"],p["lower_back_z"],"18.00 GRIP")]:
        a,b=section(yy,top);_,d=section(yy,bottom)
        dim(a,b,a,d,s,False)
    a,b=section(89.5,KEYBOARD_HEIGHT);c,d=section(134.4,0)
    rect(a,b,c-a,d-b,0,"#c19e67")
    label(466,653,f"1.45 pocket • {KEYBOARD_HEIGHT:.2f} peak keyboard stack","fine")
    label(466,670,f"{DOME_ARRAY_HEIGHT:.2f} dome array + 0.85 PET + 0.15 emboss","fine")
    line(590,673,*section(109,KEYBOARD_HEIGHT))
    label(32,862,"Flat keyboard deck • Front Cu contact window y = 89…138 • F.Mask only over ENIG contacts","note")
    label(32,883,"Nominal envelope and connector openings • Locate production parts to qualified vendor drawings","fine note")
    svg.append("</svg>")
    image="\n".join(svg)+"\n"
    (dest/"enclosure_orthographic.svg").write_text(image,encoding="utf8")
    (dest/"enclosure_orthographic.png").write_bytes(
        resvg_py.svg_to_bytes(svg_string=image,width=2360,height=1810))
