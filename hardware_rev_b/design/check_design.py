"""Check the actual board pad map and enforce the Rev B carrier contracts."""

from pathlib import Path

import json
import pcbnew as k
root=Path(__file__).resolve().parents[1]
b=k.LoadBoard(str(root/"kicad/CoTerm-1_RevB.kicad_pcb"))
get=b.FindFootprintByReference
def net(ref,pin):return get(ref).FindPadByNumber(str(pin)).GetNetname()
def check(ref,assignments):
    for pin,name in assignments.items():
        actual=net(ref,pin)
        assert actual==name,(ref,pin,actual,name)
check("U5",{39:"ETH_SCLK",38:"ETH_MOSI",4:"ETH_MISO",34:"ETH_CS",25:"ETH_INT",35:"TP_IRQ",21:"LCD_RST",23:"LTE_EN"})
check("U9",{1:"BGRES",2:"AV18_RX",3:"RX_P",4:"RX_N",5:"GND",6:"TX_P",7:"TX_N",8:"AV18_TX",9:"ETH_3V3",12:"IRQ_STRAP",15:"ETH_3V3",17:"ETH_CS",18:"ETH_SCLK",19:"ETH_MOSI",20:"ETH_MISO",21:"ETH_3V3",22:"GND",24:"ETH_INT",25:"ETH_LINK",26:"ETH_SPEED",27:"ETH_RST",29:"ETH_3V3",30:"ETH_XO",31:"ETH_XI",32:"GND",33:"GND"})
check("J9",{1:"TX_P",2:"TX_N",3:"RX_P",4:"AV18_TX",5:"AV18_RX",6:"RX_N",8:"CHASSIS",9:"LED_G_A",10:"ETH_LINK",11:"ETH_SPEED",12:"LED_Y_A","SH":"CHASSIS"})
for ref in ["R55","C55"]:check(ref,{1:"CHASSIS",2:"GND"})
check("U7",{2:"ETH_RST",3:"ROW5",8:"ROW0",9:"COL0",18:"COL9"})
check("U2",{9:"GND"});check("J7",{4:"LCD_RST",10:"SCL",11:"LCD_RST",12:"SDA",13:"TP_IRQ"})
check("R43",{1:"LTE_IO_3V3",2:"W_DISABLE_N"});check("J5",{20:"W_DISABLE_N",24:"LTE_IO_3V3",2:"V_LTE",39:"V_LTE",41:"V_LTE",52:"V_LTE"})
check("R20",{1:"CC1",2:"GND"});check("R21",{1:"CC2",2:"GND"})
for pin in (15,16,24,26,28,29,30):assert net("U5",pin).startswith("unconnected-")
check("U5",{27:"BOOT_N"})
assert get("U9").GetValue()=="DM9051NP" and get("R44").GetValue()=="6.8k"
assert all(get(f"R{n}").GetValue()=="49.9" for n in (48,49,50,51))
assert all(get(f"SW{n}") and get(f"D{n}").GetValue()=="BAT54WS" for n in range(1,56))
assert not any(get(x) for x in ("R6","R7","R40","R41","R42","Q6","Q8","Q9","J8"))
outline=k.SHAPE_POLY_SET()
assert b.GetBoardPolygonOutlines(outline,False)
box=outline.BBox()
assert (k.ToMM(box.GetWidth()),k.ToMM(box.GetHeight()),b.GetCopperLayerCount())==(122,143,4)
z=next(z for z in b.Zones() if z.GetZoneName()=="Magnetics barrier - all copper")
assert all(z.IsOnLayer(l) for l in (k.F_Cu,k.In1_Cu,k.In2_Cu,k.B_Cu))
assert z.GetDoNotAllowTracks() and z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills()
for p in b.GetPads():
    if p.GetAttribute()==k.PAD_ATTRIB_NPTH:continue
    assert not z.Outline().Contains(p.GetPosition()),(p.GetNumber(),p.GetNetname())
settings=json.loads((root/"kicad/CoTerm-1_RevB.kicad_pro").read_text(encoding='utf8'))
assert not settings["board"]["design_settings"]["drc_exclusions"]
print("Checked GPIOs, PHY power and straps, MDI, shield, 55 keys, WWAN, 4-layer outline, magnetics keepout and DRC exclusions.")


