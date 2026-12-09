"""Check the actual board pad map and enforce the Rev B carrier contracts."""

from pathlib import Path
from collections import defaultdict
from math import hypot

import json
import pcbnew as k
from circuit import BRIDGE_FOOTPRINT, DOME, matrix, parts
root=Path(__file__).resolve().parents[1]
b=k.LoadBoard(str(root/"kicad/CoTerm-1_RevB.kicad_pcb"))
get=b.FindFootprintByReference
def net(ref,pin):return get(ref).FindPadByNumber(str(pin)).GetNetname()
def footprint_id(f):
    fp=f.GetFPID()
    return f"{fp.GetLibNickname()}:{fp.GetLibItemName()}"
def check(ref,assignments):
    for pin,name in assignments.items():
        actual=net(ref,pin)
        assert actual==name,(ref,pin,actual,name)
check("U5",{39:"ETH_SCLK",38:"ETH_MOSI",4:"ETH_MISO",34:"ETH_CS",25:"ETH_INT",35:"TP_IRQ",21:"LCD_RST",23:"LTE_EN",13:"USB_N",14:"USB_P",36:"UART_RX",37:"UART_TX"})
check("U9",{1:"BGRES",2:"AV18_RX",3:"RX_P",4:"RX_N",5:"GND",6:"TX_P",7:"TX_N",8:"AV18_TX",9:"ETH_3V3",12:"IRQ_STRAP",15:"ETH_3V3",17:"ETH_CS",18:"ETH_SCLK",19:"ETH_MOSI",20:"ETH_MISO",21:"ETH_3V3",22:"GND",24:"ETH_INT",25:"ETH_LINK",26:"ETH_SPEED",27:"ETH_RST",29:"ETH_3V3",30:"ETH_XO",31:"ETH_XI",32:"GND",33:"GND"})
check("J9",{1:"TX_P",2:"TX_N",3:"RX_P",4:"AV18_TX",5:"AV18_RX",6:"RX_N",8:"CHASSIS",9:"LED_G_A",10:"ETH_LINK",11:"ETH_SPEED",12:"LED_Y_A","SH":"CHASSIS"})
for ref in ["R55","C55"]:check(ref,{1:"CHASSIS",2:"GND"})
check("U7",{2:"ETH_RST",3:"ROW5",8:"ROW0",9:"COL0",18:"COL9"})
check("U2",{9:"GND"});check("J7",{4:"LCD_RST",10:"SCL",11:"LCD_RST",12:"SDA",13:"TP_IRQ"})
check("R43",{1:"LTE_IO_3V3",2:"W_DISABLE_N"});check("J5",{20:"W_DISABLE_N",24:"LTE_IO_3V3",2:"V_LTE",36:"USB_N",38:"USB_P",39:"V_LTE",41:"V_LTE",52:"V_LTE"})
check("R20",{1:"CC1",2:"GND"});check("R21",{1:"CC2",2:"GND"})
for pin in (11,15,16,24,26,28,29,30):assert net("U5",pin).startswith("unconnected-")
check("U5",{27:"BOOT_N"})
check("J2",{1:"UART_TX",2:"UART_RX",3:"GND"})
check("U10",{2:"GND",3:"PORT_P",4:"PORT_N",5:"3V3",6:"3V3",7:"3V3",8:"USB_VBUS_SNS",
             9:"USB_BR_RST",19:"USB_RTS",20:"UART_BR_RX",21:"UART_BR_TX",23:"USB_DTR",25:"GND"})
check("Q10",{1:"AUTO_EN_BASE",2:"USB_RTS",3:"EN"})
check("Q11",{1:"AUTO_BOOT_BASE",2:"USB_DTR",3:"BOOT_N"})
check("SW56",{1:"BOOT_N",2:"GND"})
check("SW57",{1:"EN",2:"GND"})
check("SW58",{1:"PTT_EXT",2:"GND"})
assert get("SW58").GetOrientationDegrees()%360==270
for ref, value, a, c in [
    ("R56","10k","USB_DTR","AUTO_EN_BASE"),("R57","10k","USB_RTS","AUTO_BOOT_BASE"),
    ("R58","470","UART_BR_TX","UART_RX"),("R59","470","UART_BR_RX","UART_TX"),
    ("R60","22.1k","VBUS","USB_VBUS_SNS"),("R61","47.5k","USB_VBUS_SNS","GND"),
    ("R62","1k","3V3","USB_BR_RST"),("C56","4.7u","3V3","GND"),
    ("C57","100n","3V3","GND"),("C24","1u","EN","GND"),
]:
    check(ref,{1:a,2:c})
    assert get(ref).GetValue()==value, ref
assert get("U10").GetValue()=="CP2102N-A02-GQFN24" and get("U10").GetLayer()==k.B_Cu
assert footprint_id(get("U10"))==BRIDGE_FOOTPRINT
for ref in ("Q10","Q11"):
    assert get(ref).GetValue()=="MMBT3904" and get(ref).GetLayer()==k.B_Cu
for dtr,rts,expected in [(1,1,()),(0,0,()),(1,0,("EN",)),(0,1,("BOOT_N",))]:
    voltage={"USB_DTR":dtr,"USB_RTS":rts}
    pulled=tuple(net(q,3) for q,r in [("Q10","R56"),("Q11","R57")]
                 if voltage[net(r,1)]>voltage[net(q,2)])
    assert pulled==expected,(dtr,rts,pulled)
endpoints=defaultdict(list)
for f in b.GetFootprints():
    for pad in f.Pads():
        endpoints[pad.GetNetname()].append((f.GetReference(),pad.GetNumber()))
assert sorted(endpoints["USB_N"])==[("J5","36"),("U5","13")]
assert sorted(endpoints["USB_P"])==[("J5","38"),("U5","14")]
assert sorted(endpoints["PORT_N"])==[("D63","1"),("J3","A7"),("J3","B7"),("U10","4")]
assert sorted(endpoints["PORT_P"])==[("D62","1"),("J3","A6"),("J3","B6"),("U10","3")]

def route_length(name):
    tracks=[t for t in b.GetTracks() if t.GetNetname()==name]
    vias=[t for t in tracks if t.GetClass()=="PCB_VIA"]
    segments=[t for t in tracks if t.GetClass()=="PCB_TRACK"]
    assert len(vias)==2 and {t.GetLayer() for t in segments}=={k.B_Cu,k.F_Cu}, name
    ends=defaultdict(int)
    for t in segments:
        for p in (t.GetStart(),t.GetEnd()):
            ends[p.x,p.y,t.GetLayer()]+=1
    for via in vias:
        p=via.GetPosition()
        for layer in (k.F_Cu,k.B_Cu):
            ends[p.x,p.y,layer]+=1
    assert sum(count==1 for count in ends.values())==2 and max(ends.values())==2, name
    return sum(k.ToMM(t.GetLength()) for t in segments)

native=[route_length(name) for name in ("USB_N","USB_P")]
assert abs(native[0]-native[1])<=.25,native
assert get("U9").GetValue()=="DM9051NP" and get("R44").GetValue()=="6.8k"
assert all(get(f"R{n}").GetValue()=="49.9" for n in (48,49,50,51))
placements={p.ref:p for p in parts}
for n,_,_,_,row,col,x,y in matrix:
    sw,diode=get(f"SW{n}"),get(f"D{n}")
    assert footprint_id(sw)==DOME and sw.GetLayer()==k.F_Cu
    assert hypot(k.ToMM(sw.GetPosition().x)-x,k.ToMM(sw.GetPosition().y)-y)<.001
    assert len(list(sw.Pads()))==2
    for pad in sw.Pads():
        assert set(pad.GetLayerSet().Seq())=={k.F_Cu,k.F_Mask}
    assert diode.GetValue()=="BAT54WS" and diode.GetLayer()==k.B_Cu
    dx,dy=placements[f"D{n}"].pos
    assert hypot(k.ToMM(diode.GetPosition().x)-dx,k.ToMM(diode.GetPosition().y)-dy)<.001
    check(f"SW{n}",{1:f"ROW{row}",2:f"K{n}"})
    check(f"D{n}",{1:f"COL{col}",2:f"K{n}"})
assert not any(get(x) for x in ("U6","R22","R6","R7","R40","R41","R42","Q6","Q8","Q9","J8"))
for p in b.GetPads():
    y=k.ToMM(p.GetPosition().y)
    if 89<=y<=138:
        assert not p.IsOnLayer(k.F_Paste), (p.GetParent().GetReference(),y)
outline=k.SHAPE_POLY_SET()
assert b.GetBoardPolygonOutlines(outline,False)
box=outline.BBox()
assert (k.ToMM(box.GetWidth()),k.ToMM(box.GetHeight()),b.GetCopperLayerCount())==(122,143,4)
assert b.GetDesignSettings().GetBoardThickness()==k.FromMM(1.6)
enclosure=json.loads((root/"mechanical_cad/enclosure.json").read_text(encoding="utf8"))
for i,(x,y) in enumerate(enclosure["mounts"],1):
    hole=get(f"H{i}")
    assert hypot(k.ToMM(hole.GetPosition().x)-x,k.ToMM(hole.GetPosition().y)-y)<.001
    assert next(iter(hole.Pads())).GetDrillSize().x==k.FromMM(2.7)
mic_hole=next(p for p in get("MK1").Pads() if p.GetAttribute()==k.PAD_ATTRIB_NPTH)
assert (k.ToMM(mic_hole.GetPosition().x),k.ToMM(mic_hole.GetPosition().y))==(65,4.29)
z=next(z for z in b.Zones() if z.GetZoneName()=="Magnetics barrier - all copper")
assert all(z.IsOnLayer(l) for l in (k.F_Cu,k.In1_Cu,k.In2_Cu,k.B_Cu))
assert z.GetDoNotAllowTracks() and z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills()
for p in b.GetPads():
    if p.GetAttribute()==k.PAD_ATTRIB_NPTH:continue
    assert not z.Outline().Contains(p.GetPosition()),(p.GetNumber(),p.GetNetname())
settings=json.loads((root/"kicad/CoTerm-1_RevB.kicad_pro").read_text(encoding='utf8'))
assert not settings["board"]["design_settings"]["drc_exclusions"]
print(f"Checked both USB paths, DevKitC auto-reset, 55 paste-free dome contacts and rear diodes, Ethernet and carrier rules. Native USB D−/D+ {native[0]:.3f}/{native[1]:.3f} mm.")


