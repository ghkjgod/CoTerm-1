"""Generate the hierarchical schematic and local symbol library from circuit.py."""
from circuit import *
from key_sheet import key_page
import json
from collections import defaultdict
from uuid import uuid5,NAMESPACE_URL
from math import ceil

def uid(key): return str(uuid5(NAMESPACE_URL,"https://coterm.hw/rev-b/"+key))
def q(s): return json.dumps(str(s),ensure_ascii=False)
def eff(size=1.0,extra=""):return f"(effects (font (size {size} {size})) {extra})"
def prop(k,v,x=0,y=0,show=True):
    return f'(property {q(k)} {q(v)} (at {x:.3f} {y:.3f} 0) {eff(1.1,"" if show else "(hide yes)")})'
def label(net,x,y,flip,tag):
    angle=0 if flip else 180
    return f'(global_label {q(net)} (shape bidirectional) (at {x:.3f} {y:.3f} {angle}) {eff(0.93,"(justify "+("left" if flip else "right")+")")} (uuid {uid(tag)}))'
def text(t,x,y,size=1.4):
    return f'(text {q(t)} (at {x:.3f} {y:.3f} 0) {eff(size,"(justify left bottom)")} (uuid {uid(t+str(x)+str(y))}))'
def line(points):
    return '(polyline (pts '+ ' '.join(f'(xy {x} {y})' for x,y in points)+') (stroke (width 0.25)(type default))(fill(type none)))'
def library(p):
    kind=re.match("[A-Za-z]+",p.ref)[0]
    n=len(p.pins)
    small=n==2 and kind in ["D","C","L","R","SW"]
    w=2.54 if small else 10.16
    nleft=ceil(n/2)
    top=0 if small else (nleft-1)*1.27
    h=top+1.27
    if small:
        if kind=="C":g=line([(-2.54,0),(-.5,0)])+line([(-.5,-1),(-.5,1)])+line([(.5,-1),(.5,1)])+line([(.5,0),(2.54,0)])
        elif kind=="D":g=line([(-2.54,0),(2.54,0)])+line([(-.95,-1),(-.95,1)])+line([(-.95,0),(.95,1),(.95,-1),(-.95,0)])
        elif kind=="SW":g=line([(-2.54,0),(-1.6,0),(1.4,1.3)])+line([(1.6,0),(2.54,0)])
        elif kind=="L":g=line([(-2.54,0),(-1.9,1),(-1.3,0),(-.65,1),(0,0),(.65,1),(1.3,0),(1.9,1),(2.54,0)])
        else:g=line([(-2.54,-.75),(-2.54,.75),(2.54,.75),(2.54,-.75),(-2.54,-.75)])
    else:g=f'(rectangle (start {-w} {h})(end {w} {-h})(stroke(width 0.25)(type default))(fill(type background)))'
    pins=[]
    for idx,num in enumerate(p.pins):
        right=idx>=nleft
        xx=(w+2.54)*(1 if right else -1)
        yy=top-(idx%nleft)*2.54
        pname=p.names.get(num,"~" if small else num)
        g+=f'(pin {p.types.get(num,"passive")} line (at {xx:.3f} {yy:.3f} {180 if right else 0})(length 2.54)(name {q(pname)} {eff(.85)})(number {q(num)} {eff(.85)}))'
        pins.append((num,xx,yy,right))
    symname=kind if small else re.sub(r'[^a-zA-Z0-9_]','_',p.mpn)
    # Body terminals have invariant numbers for each two-terminal family.
    pat=f'(symbol "{{name}}" (pin_names (offset 0.5) {"(hide yes)" if small else ""})(exclude_from_sim no)(in_bom yes)(on_board yes)'+prop("Reference",kind)+prop("Value",symname)+f'(symbol "{symname}_1_1" {g}))'
    return symname,pat,pins,h

SHEETS=list(dict.fromkeys(p.sheet for p in parts))
ROOT_ID=uid("root")
groups=defaultdict(list)
registry={}
bridge_name=BRIDGE_SYMBOL.split(":")[1]
bridge_symbol=(KICAD/"symbols/Interface_USB.kicad_sym").read_text(encoding="utf8").split(
    f'\n\t(symbol "{bridge_name}"',1)[1].split('\n\t(symbol "',1)[0].rstrip()

def bridge_pins():
    for pin in re.split(r'\n\s*\(pin (?=\w+ \w+)',bridge_symbol)[1:]:
        num=re.search(r'\(number "([^"]+)',pin)[1]
        x,y,angle=map(float,re.search(r'\(at ([^)]+)',pin)[1].split())
        yield num,x,y,angle

def bridge_power(x,y):
    def wire(x1,y1,x2,y2):
        return (f'(wire (pts (xy {x1:.3f} {y1:.3f})(xy {x2:.3f} {y2:.3f}))'
                f'(stroke(width 0)(type default))(uuid {uid(f"U10wire/{x1}/{y1}/{x2}/{y2}")}))')
    top=y-30.48
    bottom=y+30.48
    return (''.join(wire(x+dx,y-27.94,x+dx,top) for dx in (-2.54,0,2.54))
            + wire(x-2.54,top,x,top)+wire(x,top,x+2.54,top)
            + f'(junction(at {x:.3f} {top:.3f})(diameter 0)(color 0 0 0 0)(uuid {uid("U10-power-junction")}))'
            + label("3V3",x+2.54,top,True,"U10-power")
            + wire(x,y+27.94,x,bottom)+label("GND",x,bottom,True,"U10-ground"))

for p in parts:
    if p.ref=="U10":
        groups[p.sheet].append((p,BRIDGE_SYMBOL,list(bridge_pins()),33.02))
        continue
    name,pat,pins,h=library(p)
    if name in registry:assert registry[name]==pat,name
    registry[name]=pat;groups[p.sheet].append((p,name,pins,h))
def write():
    OUT.mkdir(exist_ok=True)
    (OUT/'CoTerm.kicad_sym').write_text('(kicad_symbol_lib (version 20241209)(generator kicad_symbol_editor)\n'+'\n'.join(v.replace('{name}',k) for k,v in registry.items())+'\n)',encoding='utf8')
    (OUT/'sym-lib-table').write_text('(sym_lib_table (version 7)(lib (name "CoTerm")(type "KiCad")(uri "\u0024{KIPRJMOD}/CoTerm.kicad_sym")(options "")(descr "CoTerm Rev B")))\n')
    def doc(ident,lib,body,paper="A3",title="System"):
        return f'(kicad_sch (version 20250114)(generator eeschema)(uuid {ident})(paper "{paper}")(title_block (title {q("CoTerm-1  /  "+title)})(rev "B")(company "CoTerm-1 open hardware"))(lib_symbols {lib})\n{body}\n(embedded_fonts no))'
    root=text("CoTerm-1   /   Handheld SSH terminal",25.4,25.4,3)+text("Rev B   |   4-layer mainboard   |   Global labels connect the following sheets",25.4,34.29)
    for idx,group in enumerate(SHEETS):
        name=group.replace(" ","_")
        sid=uid("sheet/"+group)
        path="/"+ROOT_ID+"/"+sid
        a,b=25.4+88.9*(idx%3),52.07+31.75*(idx//3)
        root+=f'(sheet (at {a:.3f} {b:.3f})(size 69.85 16.51)(stroke(width 0.3)(type default))(fill(color 0 0 0 0))(uuid {sid})'+prop("Sheetname",group,a+24,b-2)+prop("Sheetfile",name+".kicad_sch",a+24,b+19)+f'(instances(project "CoTerm-1_RevB"(path "/{ROOT_ID}" (page "{idx+2}")))))'
        body=text(group,15.24,15.24,2.4)
        notes={
            "Power path":"BT1 through Q1 and Q4/Q5 to the protected pack. U2 selects USB or pack. U3 supplies 3V3.",
            "Modem supply":"U4 converts SYS to 3.79 V. Keep both switch loops tight. Check burst voltage directly at the slot.",
            "MCU and USB":"J3 connects to the self-powered UART0 bridge. Native USB goes directly to the LTE card at J5.",
            "Storage and SIM":"J5 pins 2/39/41/52 use V_LTE. U8 powers pin 24 at 3.3 V. J6 takes SIM power from the card.",
            "Display and microphone":"J7 carries the panel SPI bus and I2C touch signals. MK1 samples the left I2S slot through its acoustic inlet.",
            "Keyboard controller":"U7 scans R0 to R5 and C0 to C9. Read the key event FIFO on KEY_IRQ; the next five sheets follow the physical rows."
        }
        notes["Ethernet"]="SPI3 / 10-100BASE-TX. J9 pins 4 and 5 are independent center taps. PHY-side ESD returns to GND."
        if group in notes:body+=text(notes[group],15.24,20.32,1.35)
        used=set()
        x,y=44.45,26.67
        for p,sym,pinpos,h in groups[group]:
            if y+2*h+13>253:
                x+=76.2;y=26.67
            origin=y+h+5.08
            used.add(sym)
            lib_id=sym if sym==BRIDGE_SYMBOL else "CoTerm:"+sym
            body+=f'(symbol (lib_id "{lib_id}")(at {x:.3f} {origin:.3f} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid {uid(p.ref)})'+prop("Reference",p.ref,x,y)+prop("Value",p.value,x,y+2.54)+prop("Footprint",p.fp,show=False)+prop("MPN",p.mpn,show=False)+f'(instances(project "CoTerm-1_RevB"(path "{path}"(reference {q(p.ref)})(unit 1)))))'
            if sym==BRIDGE_SYMBOL:
                body+=bridge_power(x,origin)
            for num,xx,yy,right in pinpos:
                px,py=x+xx,origin-yy
                tag=p.ref+"."+num
                if sym==BRIDGE_SYMBOL:
                    if right in (90,270):continue
                    right=right==180
                if p.pins[num]:body+=label(p.pins[num],px,py,right,tag)
                elif p.types.get(num)!="no_connect":body+=f'(no_connect(at {px:.3f} {py:.3f})(uuid {uid(tag)}))'
            y+=2*h+12.7
        # Source declarations at the physical supply/return entry and protected cell node.
        if group in ("Power path","Ethernet"):
            for j,net in enumerate(["ETH_3V3"] if group=="Ethernet" else ["VBUS","GND","CELL_N","PROT_VCC","SYS"]):
                j += 5 if group=="Ethernet" else 0
                sx,sy=377.19,50.8+10.16*j
                body+=f'(symbol(lib_id "power:PWR_FLAG")(at {sx} {sy:.3f} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid("flag"+net)})'+prop("Reference","#FLG0"+str(j+1),show=False)+prop("Value","PWR_FLAG",sx,sy-4)+f'(instances(project "CoTerm-1_RevB"(path "{path}"(reference "#FLG0{j+1}")(unit 1)))))'+label(net,sx,sy,True,"flagnet"+net)
        lib='\n'.join(registry[k].replace('{name}',"CoTerm:"+k) for k in sorted(used) if k!=BRIDGE_SYMBOL)
        if BRIDGE_SYMBOL in used:
            lib+=f'\n(symbol "{BRIDGE_SYMBOL}"'+bridge_symbol
        if group in ("Power path","Ethernet"):
            ps=(KICAD/"symbols/power.kicad_sym").read_text(encoding='utf8')
            flag=ps.split('\n\t(symbol "PWR_FLAG"',1)[1].split('\n\t(symbol "',1)[0].rstrip()
            lib+='\n(symbol "power:PWR_FLAG"'+flag
        paper="A3"
        if group=="Ethernet":
            from ethernet_page import ethernet_page
            body=ethernet_page(groups[group],(uid,q,prop,eff,label,text))
        if group.startswith("Keys "):
            body=key_page(group,groups[group],(uid,q,prop,eff,label,text));paper="A4"
        (OUT/(name+".kicad_sch")).write_text(doc(uid("page/"+group),lib,body,paper,group),encoding="utf8")
    (OUT/"CoTerm-1_RevB.kicad_sch").write_text(doc(ROOT_ID,"",root+f'(sheet_instances(path "/" (page "1")))'),encoding="utf8")
if __name__=="__main__":write()



