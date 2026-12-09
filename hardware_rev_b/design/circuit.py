"""Rev B component, pin and placement definitions. Coordinates in mm, front view."""
from pathlib import Path
from dataclasses import dataclass
import re
import os

ROOT = Path(__file__).resolve().parents[1]
KICAD = Path(os.environ.get("KICAD_ROOT", r"D:\Program Files\KiCad\10.0")) / "share/kicad"
OUT = ROOT / "kicad"
P, G = "3V3", "GND"
KEYS = [
    "Esc 1 2 3 4 5 6 7 8 9 0 Bksp".split(),
    "Tab Q W E R T Y U I O P".split(),
    "Ctrl A S D F G H J K L Enter".split(),
    "Shift Z X C V B N M , . Up".split(),
    "Fn Alt Grave Minus Space Slash Semi Left Down Right".split(),
]
GPIO = {0:"BOOT_N",1:"ETH_SCLK",2:"ETH_MOSI",4:"ETH_MISO",5:"PTT_N",6:"KEY_IRQ",7:"SCL",8:"SDA",
        9:"LCD_CS",10:"LCD_DC",11:"LCD_MOSI",12:"LCD_CLK",13:"LCD_RST",14:"BL_PWM",
        15:"SD_CLK",16:"SD_CMD",17:"SD_D0",18:"-",19:"USB_N",20:"USB_P",21:"LTE_EN",
        38:"MIC_CLK",39:"MIC_WS",40:"MIC_DATA",41:"ETH_CS",42:"TP_IRQ",43:"UART_TX",44:"UART_RX",48:"ETH_INT"}
@dataclass
class Part:
    ref:str
    value:str
    fp:str
    pins:dict
    names:dict
    types:dict
    pos:tuple
    side:str
    rot:int
    sheet:str
    mpn:str
    usd:float

parts=[]
sheet="Power path"
def add(ref,val,fp,pins,pos,price,mpn=None,side="B",rot=0,names=None,types=None):
    if val in ("AO3400A","2N7002","BSS84","DMN1019USN-7"): names={1:"G",2:"S",3:"D"}
    if isinstance(pins,str): pins={i:n for i,n in enumerate(pins.split(),1)}
    pins={str(k):(None if v=="-" else v) for k,v in pins.items()}
    parts.append(Part(ref,val,fp,pins,{str(k):v for k,v in (names or {}).items()},
                      {str(k):v for k,v in (types or {}).items()},pos,side,rot,sheet,mpn or val,price))

def stock(ref,lib,name,val,pins,pos,price,**kw):
    s=(KICAD/"symbols"/(lib+".kicad_sym")).read_text(encoding="utf8")
    s=s.split('\n\t(symbol "'+name+'"',1)[1].split('\n\t(symbol "',1)[0]
    names,types={},{}
    for pin in re.split(r'\n\s*\(pin (?=\w+ \w+)',s)[1:]:
        num=re.search(r'\(number "([^"]+)',pin)[1]
        names[num]=re.search(r'\(name "([^"]+)',pin)[1]
        types[num]=pin.split()[0]
    fp=re.search(r'\(property "Footprint" "([^"]+)',s)[1]
    add(ref,val,kw.pop("fp",fp),pins,pos,price,names=names,types=types,**kw)
    assert set(names)==set(parts[-1].pins), (ref,set(names)^set(parts[-1].pins))

RFP="Resistor_SMD:R_0603_1608Metric"
CFP="Capacitor_SMD:C_0603_1608Metric"
SOT="Package_TO_SOT_SMD:SOT-23"
KEY="Button_Switch_SMD:SW_SPST_SKQG_WithStem"
DOME="CoTerm:MetalDome_4p5mm_ENIG"
BRIDGE_SYMBOL="Interface_USB:CP2102N-Axx-xQFN24"
BRIDGE_FOOTPRINT="Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm"
DOME_ARRAY_HEIGHT=.35
OVERLAY_HEIGHT=1.00
KEYBOARD_HEIGHT=DOME_ARRAY_HEIGHT+OVERLAY_HEIGHT
def key_width(key):
    return 18 if key=="Space" else 8.6

def r(n,val,a,b,x,y,**kw):
    suffix=val[-1].upper() if val[-1].lower() in ("k","m") else "R"
    digits=val[:-1] if suffix in ("K","M") else val
    marking=digits.replace(".",suffix) if "." in digits else digits+suffix
    mpn="RC0603FR-07"+marking+"L"
    add("R"+str(n),val,RFP,{1:a,2:b},(x,y),.009,mpn,**kw)
def c(n,val,a,b,x,y,**kw):
    pkg,mpn,cost={
        "100n":(CFP,"GRM188R71C104KA01D",.012),"1u":(CFP,"GRM188R71A105KA61D",.023),
        "47n":(CFP,"GRM188R71C473KA01D",.018),"680p":(CFP,"GRM1885C1H681JA01D",.025),
        "4.7u":("Capacitor_SMD:C_0805_2012Metric","GRM21BR71A475KA73L",.055),
        "10u":("Capacitor_SMD:C_0805_2012Metric","GRM21BR61A106KE19L",.055),
        "22u":("Capacitor_SMD:C_1206_3216Metric","GRM31CR61A226KE15L",.13),
        "100u":("Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D","T520D107M010ATE055",.91),
        "470u":("Capacitor_Tantalum_SMD:CP_EIA-7343-43_Kemet-X","T520X477M006ATE015",2.1)}[val]
    add("C"+str(n),val,pkg,{1:a,2:b},(x,y),cost,mpn,**kw)
def tvs(n,net,x,y,**kw):
    add("D"+str(n),"ESD9B5.0ST5G","Diode_SMD:D_SOD-923",{1:net,2:G},(x,y),.065,**kw)
def sw(n,value,net,x,y,**kw):
    add("SW"+str(n),value,KEY,{1:net,2:G},(x,y),.145,"SKQGAFE010",**kw)

# Low-side reverse insertion disconnect followed by independent cell protection.
add("BT1","18650 holder","Battery:BatteryHolder_Keystone_1042_1x18650","CELL_P CELL_RAW_N",(105,49),2.65,"1042",rot=90)
add("Q1","DMN1019USN-7",SOT,"REV_GATE CELL_N CELL_RAW_N",(88,33),.24,names={1:"G",2:"S",3:"D"})
add("Q2","BSS84",SOT,"CELL_P CELL_RAW_N REV_DET",(84,33),.07,names={1:"G",2:"S",3:"D"})
add("Q3","MMBT3904",SOT,"REV_BASE CELL_N REV_GATE",(80,33),.04,names={1:"B",2:"E",3:"C"})
r(1,"100k","CELL_P","REV_GATE",88,29);r(2,"10k","REV_DET","REV_BASE",84,29);r(3,"100k","REV_BASE","CELL_N",80,29)
c(1,"1u","REV_BASE","REV_DET",82,36)
stock("U1","Battery_Management","DW01A","DW01A-G","DSG_GATE PACK_CS CHG_GATE - PROT_VCC CELL_N",(84,42),.16)
r(4,"100","CELL_P","PROT_VCC",88,41);c(2,"100n","PROT_VCC","CELL_N",87,44);r(5,"1k","PACK_CS",G,81,45)
for n,gate,src,x in [(4,"DSG_GATE","CELL_N",79),(5,"CHG_GATE",G,75)]:
    add("Q"+str(n),"DMN1019USN-7",SOT,{1:gate,2:src,3:"FET_D"},(x,41),.24,names={1:"G",2:"S",3:"D"})
stock("U2","Battery_Management","BQ25895RTW","BQ25895RTWR",
      "VBUS - - CHG_STAT SCL SDA - GND GND ILIM TS - CELL_P CELL_P SYS SYS GND GND CHG_SW CHG_SW BOOTCAP REGN PMID - GND",
      (56,39),2.65,fp="Package_DFN_QFN:Texas_RTW_WQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm")
r(8,"130","ILIM",G,59,43)
r(9,"5.23k","REGN","TS",59,46);r(10,"30.1k","TS",G,62,46)
add("J1","Battery-wall NTC","Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical","TS GND",(89,55),.12,"B2B-PH-K-S(LF)(SN)",rot=90)
c(3,"1u","VBUS",G,52,40);c(4,"10u","PMID",G,54,35);c(5,"4.7u","REGN",G,59,36)
c(6,"47n","BOOTCAP","CHG_SW",58,42)
add("L1","1uH","Inductor_SMD:L_Coilcraft_XAL6030-XXX","CHG_SW SYS",(53,46),1.10,"XAL6030-102MEC")
c(7,"22u","SYS",G,54,51);c(8,"22u","SYS",G,58,51);c(9,"10u","CELL_P",G,61,41)
add("SW60","POWER","Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02",{1:G,2:"RUN_SYS",3:"SYS","SH":G},(2.6,99),.14,"MSK12C02",rot=90)
stock("U3","Regulator_Switching","TPS63060","TPS63060DSCR","CORE_SW1 SYS RUN_SYS GND - VAUX GND CORE_FB 3V3 CORE_SW2 GND",(68,54),1.74)
c(10,"10u","SYS",G,65,52);c(11,"100n","VAUX",G,67,57);r(11,"560k",P,"CORE_FB",71,55);r(12,"100k","CORE_FB",G,71,57)
add("L2","1.5uH","Inductor_SMD:L_Coilcraft_XAL4020-XXX","CORE_SW1 CORE_SW2",(68,49),.61,"XAL4020-152MEC")
for i,x in enumerate([64,68,72]):c(12+i,"22u",P,G,x,61)

sheet="Modem supply"
ltpins="GND LTE_SW2 V_LTE V_LTE LTE_SW2 GND - LTE_VCC LTE_FB LTE_VC GND LTE_VCC LTE_VCC LTE_RT LTE_EN SYS GND LTE_SW1 SYS SYS LTE_SW1 GND BST1 - GND - - BST2 GND"
ln="PGND SW2 PVOUT PVOUT SW2 PGND PGOOD SVCC FB VC SGND MPPC VCC RT RUN VIN PGND SW1 PVIN PVIN SW1 PGND BST1 NC SYNC NC NC BST2 EP".split()
add("U4","LTC3119EUFD#PBF","Package_DFN_QFN:QFN-28-1EP_4x5mm_P0.5mm_EP2.65x3.65mm",ltpins,(46,68),7.85,names=dict(enumerate(ln,1)),types={1:"power_in",3:"power_out",7:"open_collector",8:"power_in",9:"input",10:"output",12:"input",13:"power_out",15:"input",16:"power_in",19:"power_in",25:"input"})
add("L3","3.3uH","Inductor_SMD:L_Coilcraft_XAL6060-XXX","LTE_SW1 LTE_SW2",(45,61.5),1.30,"XAL6060-332MEC")
c(15,"100n","BST1","LTE_SW1",42,66);c(16,"100n","BST2","LTE_SW2",50,66);c(17,"4.7u","LTE_VCC",G,49,71)
c(18,"22u","SYS",G,40,69);c(19,"22u","V_LTE",G,44,72)
r(13,"374k","V_LTE","LTE_FB",50,73);r(14,"100k","LTE_FB",G,50,75)
r(15,"105k","LTE_RT",G,43,75);r(16,"78.7k","LTE_VC","LTE_COMP",46,76);c(20,"680p","LTE_COMP",G,46,78)
r(17,"100k","LTE_EN",G,40,73)
for i,(v,x,y) in enumerate([("100u",36,69),("100u",30,69),("470u",23,69)]):c(21+i,v,"V_LTE",G,x,y,rot=90)

sheet="MCU and USB"
mcu="GND 3V3 EN PTT_PIN".split()[:3]+[GPIO[i] for i in [4,5,6,7,15,16,17,18,8,19,20]]+["-","-"]+[GPIO[i] for i in [9,10,11,12,13,14,21]]+["-",GPIO[48],"-","BOOT_N","-","-","-"]+[GPIO[i] for i in [38,39,40,41,42,44,43,2,1]]+["GND","GND"]
stock("U5","RF_Module","ESP32-S3-WROOM-1","ESP32-S3-WROOM-1-N16R8"," ".join(mcu),(33,13.5),4.65,rot=180)
r(18,"10k",P,"EN",48,22);c(24,"1u","EN",G,51,22);r(19,"10k",P,"BOOT_N",48,25)
sw(56,"BOOT","BOOT_N",55,26);sw(57,"RESET","EN",65,26)
c(25,"22u",P,G,46,19);c(26,"100n",P,G,46,17)
add("J2","UART 3V3","Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical","UART_TX UART_RX GND",(59,17),.095,"Pin header 1x3 2.54 mm",rot=90)
usbpins={k+n:v for k in "AB" for n,v in {"1":G,"4":"VBUS","5":"CC1","6":"PORT_P","7":"PORT_N","8":None,"9":"VBUS","12":G}.items()}
usbpins.update(B5="CC2",SH=G)
add("J3","USB-C","Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",usbpins,(4,46),.84,"USB4105-GF-A",rot=90)
for i,n in enumerate(["CC1","CC2"]):r(20+i,"5.1k",n,G,12,44+i*2);tvs(60+i,n,9,44+i*2)
tvs(62,"PORT_P",11,49);tvs(63,"PORT_N",11,51);tvs(64,"VBUS",10,42)
stock("U10",*BRIDGE_SYMBOL.split(":"),"CP2102N-A02-GQFN24",
      "- GND PORT_P PORT_N 3V3 3V3 3V3 USB_VBUS_SNS USB_BR_RST - - - - - - - - - USB_RTS UART_BR_RX UART_BR_TX - USB_DTR - GND",
      (17,44),1.45,fp=BRIDGE_FOOTPRINT,rot=90)
c(56,"4.7u",P,G,22,44.6);c(57,"100n",P,G,20.48,47)
r(56,"10k","USB_DTR","AUTO_EN_BASE",55.2,29.8)
r(57,"10k","USB_RTS","AUTO_BOOT_BASE",56.28,31.48)
r(58,"470","UART_BR_TX","UART_RX",20.2,51)
r(59,"470","UART_BR_RX","UART_TX",23.4,50)
r(60,"22.1k","VBUS","USB_VBUS_SNS",16.2,48)
r(61,"47.5k","USB_VBUS_SNS",G,17,50)
r(62,"1k",P,"USB_BR_RST",25.35,46.4)
add("Q10","MMBT3904",SOT,"AUTO_EN_BASE USB_RTS EN",(61,21.4),.04,names={1:"B",2:"E",3:"C"})
add("Q11","MMBT3904",SOT,"AUTO_BOOT_BASE USB_DTR BOOT_N",(65,21.4),.04,names={1:"B",2:"E",3:"C"})
r(23,"2.2k",P,"SCL",46,26);r(24,"2.2k",P,"SDA",46,28)
add("D65","green","LED_SMD:LED_0603_1608Metric",{1:"CHG_STAT",2:"LED_A"},(70,22),.04,"LTST-C190KGKT",side="F")
r(25,"1k","SYS","LED_A",70,25)
add("SW58","PTT","Button_Switch_SMD:Panasonic_EVQPUJ_EVQPUA",{1:"PTT_EXT",2:G},(2.5,82),.32,"EVQ-PUJ02K",rot=270)
r(26,"10k",P,"PTT_N",10,81);r(27,"1k","PTT_EXT","PTT_N",7,80);c(28,"100n","PTT_N",G,10,83);tvs(66,"PTT_EXT",7,83)

sheet="Storage and SIM"
sd="SD_D2 SD_D3 SD_CMD 3V3 SD_CLK GND SD_D0 SD_D1 - -".split()
add("J4","microSD","Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5",{**dict(enumerate(sd,1)),"SH":G},(10.8,64),1.36,"DM3AT-SF-PEJM5",rot=90)
for i,n in enumerate(["SD_D0","SD_D1","SD_D2","SD_D3","SD_CMD"]):
    r(28+i,"10k",P,n,20+i*2.9,59)
for i,n in enumerate(["SD_D0","SD_D1","SD_D2","SD_D3","SD_CMD","SD_CLK"]):
    tvs(67+i,n,19+i*2,61.5)
c(29,"10u",P,G,17,67);c(30,"100n",P,G,17,64)
slot={i:None for i in range(1,53)}
for i in [2,39,41,52]:slot[i]="V_LTE"
slot[24]="LTE_IO_3V3"
add("U8","AP2127K-3.3TRG1","Package_TO_SOT_SMD:SOT-23-5","V_LTE GND V_LTE - LTE_IO_3V3",(26,84),.18,side="F",names={1:"VIN",2:"GND",3:"EN",4:"NC",5:"VOUT"},types={1:"power_in",2:"power_in",3:"input",4:"no_connect",5:"power_out"})
c(35,"1u","V_LTE",G,23,84,side="F")
c(36,"1u","LTE_IO_3V3",G,29,84,side="F")
for i in [4,9,15,18,21,26,27,29,34,35,37,40,43,50]:slot[i]=G
slot.update({8:"SIM_VCC",10:"SIM_IO",12:"SIM_CLK",14:"SIM_RST",20:"W_DISABLE_N",36:"USB_N",38:"USB_P","MP":G})
add("J5","LTE ONLY 3.8V","Connector_PCBEdge:BUS_PCI_Express_Mini",slot,(28,89.5),1.85,"67910-5700")
add("J6","Nano SIM push-push","CoTerm:SIM8066",{"1":"SIM_VCC","2":"SIM_RST","3":"SIM_CLK","5":G,"6":None,"7":"SIM_IO","CD":None,"SH":G},(58.25,119.5),1.07,"SIM8066-6-1-14-01-A",rot=180)
for i,n in enumerate(["SIM_IO","SIM_CLK","SIM_RST","SIM_VCC"]):tvs(73+i,n,52+i*2.8,105)
c(31,"100n","SIM_VCC",G,56,109)

r(43,"10k","LTE_IO_3V3","W_DISABLE_N",45,90)
sheet="Display and microphone"
disp="3V3 GND LCD_CS LCD_RST LCD_DC LCD_MOSI LCD_CLK PANEL_LED - SCL LCD_RST SDA TP_IRQ 3V3"
add("J7","Display flex","Connector_FFC-FPC:Hirose_FH12-14S-0.5SH_1x14-1MP_P0.50mm_Horizontal",{**dict(enumerate(disp.split(),1)),"MP":G},(60,70),.83,"FH12-14S-0.5SH(55)",side="F")
r(33,"10k",P,"PANEL_LED",72,74);add("Q7","AO3400A",SOT,"BL_PWM GND PANEL_LED",(67,74),.10);r(34,"100k","BL_PWM",G,63,75)
r(35,"10k",P,"LCD_CS",60,74);c(32,"10u",P,G,60,78)
stock("MK1","Sensor_Audio","SPH0645LM4H","SPH0645LM4H-B","MIC_WS GND GND MIC_CLK 3V3 MIC_DATA",(65,5),1.31,side="B")
c(33,"100n",P,G,68,5);r(36,"100k","MIC_DATA",G,68,8)

sheet="Keyboard controller"
tca=[f"ROW{i}" for i in reversed(range(8))]+[f"COL{i}" for i in range(10)]+["GND","EN","3V3","SDA","SCL","KEY_IRQ","GND"]
add("U7","TCA8418RTWR","Package_DFN_QFN:WQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm"," ".join(["-","ETH_RST"]+tca[2:]),(75,88),1.46,names=dict(enumerate(tca[:18]+["GND","RESET_N","VCC","SDA","SCL","INT_N","EP"],1)),types={**{n:"bidirectional" for n in range(1,19)},19:"power_in",20:"input",21:"power_in",22:"bidirectional",23:"input",24:"open_collector"})
r(37,"10k",P,"KEY_IRQ",79,88);c(34,"100n",P,G,72,88)
matrix=[]
extra=0
# Selected rear diode offsets clear the power slide, SIM and card fasteners.
# Remaining diode positions share the original front footprint centers.
diode_offsets={
    1: (1, -0.3), 2: (0, -0.02), 3: (-2, 1.78), 4: (-0, -0.62), 5: (0, -0.82),
    6: (0.4, 0.18), 7: (-1, 0.78), 8: (-0.2, -0.02), 9: (0, -0.02), 10: (-1, 1.58),
    11: (0, -0.02), 12: (-0, -0.02), 13: (0.02, -0), 14: (-0.4, -0.2), 15: (-0.62, -0),
    16: (-0.8, 0.8), 17: (-0.58, 1), 18: (-0.6, -0), 19: (-0.02, -0), 21: (-0.58, -0),
    23: (-0.02, -0), 24: (-0.78, -0.02), 25: (0.4, -0.02), 26: (-0.02, -0.02), 27: (-2.8, -0.02),
    28: (-2.38, -0.02), 29: (7, -0.02), 30: (1.78, -0.02), 31: (-0, -0.02), 32: (-0.58, -0.02),
    33: (0, -0.02), 34: (0.58, -0.02), 35: (0.82, -0), 36: (-0.6, -0), 37: (-0.22, -0),
    38: (-2.2, -0), 39: (2.3, 3.8), 40: (0, 3.8), 41: (1.78, -0), 43: (-0.58, -0),
    45: (0.58, -0), 46: (2, -1.5), 47: (0.48, 1.5), 48: (0, -0.02), 49: (1, 1.5),
    50: (0, 0.18), 51: (0, 0.18), 52: (0, 0.18), 53: (0, 0.18), 54: (0, -0.02),
    55: (0, -0.02),
}
for row,keys in enumerate(KEYS):
    sheet="Keys "+str(row+1)
    for col,key in enumerate(keys):
        if col<10: er,ec=row,col
        else: er,ec=5,extra;extra+=1
        x=([8,22,31,45,60,75,85,95,105,115][col] if row==4 else 7+col*9.8 if row==0 else 9.5+col*10.3)
        y=94+row*8.9
        n=len(matrix)+1
        matrix.append((n,key,row,col,er,ec,x,y))
        add("SW"+str(n),key,DOME,{1:f"ROW{er}",2:f"K{n}"},(x,y),0,"PCB dome contacts",side="F")
        dx,dy=diode_offsets.get(n,(0,0))
        add("D"+str(n),"BAT54WS","Diode_SMD:D_SOD-323",{1:f"COL{ec}",2:f"K{n}"},(x+dx,y+4.1+dy),.032,"BAT54WS-7-F",rot=180)



sheet="Ethernet"
# Davicom DM9051(I)-12-MCO-DS-P01, pp. 8-11 and 57. Pads 2 and 8 are LDO outputs.
names="BGRES AVDD_RX RX+ RX- AGND TX+ TX- AVDD_TX TEST3 GP1 EEDIO EECK EECS WOL VDD33 FDXLED SPI_CSN SPI_CK SPI_MOSI SPI_MISO VDD33 TEST2 GP2 INT LINKLED SPDLED RSTB GP3 VDD33 X2 X1 AGND VSS".split()
signals="BGRES AV18_RX RX_P RX_N GND TX_P TX_N AV18_TX ETH_3V3 - - IRQ_STRAP - - ETH_3V3 - ETH_CS ETH_SCLK ETH_MOSI ETH_MISO ETH_3V3 GND - ETH_INT ETH_LINK ETH_SPEED ETH_RST - ETH_3V3 ETH_XO ETH_XI GND GND"
types="passive power_out bidirectional bidirectional power_in bidirectional bidirectional power_out input bidirectional bidirectional output output output power_in open_collector input input input tri_state passive input bidirectional output open_collector open_collector input bidirectional passive output input passive passive".split()
add("U9","DM9051NP","Package_DFN_QFN:VQFN-32-1EP_5x5mm_P0.5mm_EP3.5x3.5mm",signals,(28.8, 30.45),2.68,
    names=dict(enumerate(names,1)),types=dict(enumerate(types,1)))

jack='TX_P TX_N RX_P AV18_TX AV18_RX RX_N - CHASSIS LED_G_A ETH_LINK ETH_SPEED LED_Y_A'.split()
add("J9","HR911105A","Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal",
    {**dict(enumerate(jack,1)), "SH":"CHASSIS"}, (16.8, 34.45),1.48,
    names={'1': 'TD+', '2': 'TD-', '3': 'RD+', '4': 'TCT', '5': 'RCT', '6': 'RD-', '7': 'NC', '8': 'CHS', '9': 'GREEN_A', '10': 'GREEN_K', '11': 'YELLOW_K', '12': 'YELLOW_A', 'SH': 'SHIELD'}, rot=90)

add("FB1", '600R @ 100MHz', "Inductor_SMD:L_0603_1608Metric", '3V3 ETH_3V3', (40.3, 30.95), 0.034, 'BLM18AG601SN1D', rot=90)
c(37, '100n', 'ETH_3V3', 'GND', 33.3, 28.95, rot=90)
c(38, '100n', 'ETH_3V3', 'GND', 33.3, 32.45, rot=90)
c(39, '100n', 'ETH_3V3', 'GND', 24.8, 35.45, rot=90)
c(40, '10u', 'ETH_3V3', 'GND', 35.3, 28.95, rot=90)
c(41, '100n', 'AV18_RX', 'GND', 21.5, 33.5, side="F", rot=90)
c(42, '100n', 'AV18_TX', 'GND', 24.8, 27.7, side="F", rot=90)
add("C43", '47u', "Capacitor_SMD:C_1210_3225Metric", 'AV18_RX GND', (28.3, 42.45), 0.18, 'GRM32ER61A476KE20L', rot=180)
add("C44", '47u', "Capacitor_SMD:C_1210_3225Metric", 'AV18_TX GND', (36.8, 32.95), 0.18, 'GRM32ER61A476KE20L', rot=180)
r(44, '6.8k', 'BGRES', 'GND', 27.5, 34.1, side="F", rot=90)
add("Y1", '25 MHz / CL 12 pF', "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", 'ETH_XI GND ETH_XO GND', (28, 36), 0.22, 'ABM8-25.000MHZ-12-D2Y-T', rot=90)
r(45, '1M', 'ETH_XI', 'ETH_XO', 23, 35.5, rot=90)
add("C48", '18p', "Capacitor_SMD:C_0603_1608Metric", 'ETH_XI GND', (24.1, 38), 0.022, 'GRM1885C1H180JA01D', rot=180)
add("C49", '18p', "Capacitor_SMD:C_0603_1608Metric", 'ETH_XO GND', (31.7, 35.3), 0.022, 'GRM1885C1H180JA01D', rot=180)
r(46, '10k', 'ETH_RST', '3V3', 34.8, 42.45, rot=90)
c(50, '100n', 'ETH_RST', 'GND', 36.8, 42.45, rot=90)
r(47, '10k', 'ETH_CS', '3V3', 40.8, 37.45, rot=90)
r(48, '49.9', 'TX_N', 'AV18_TX', 18, 37.3, side="F", rot=180)
r(49, '49.9', 'TX_P', 'AV18_TX', 22, 39.75, side="F")
r(50, '49.9', 'RX_P', 'AV18_RX', 23.75, 24.75, side="F")
r(51, '49.9', 'RX_N', 'AV18_RX', 21.1, 23.8, side="F", rot=90)
r(52, '4.7k', 'ETH_3V3', 'IRQ_STRAP', 34.3, 36.45, rot=90)
c(51, '1u', 'ETH_RST', 'GND', 37.8, 37.45, rot=90)
add("D77", 'PESD5V0U1UL', "Diode_SMD:D_SOD-882", 'TX_N GND', (19.7, 35.4), 0.069, 'PESD5V0U1UL,315', side="F", rot=90)
add("D78", 'PESD5V0U1UL', "Diode_SMD:D_SOD-882", 'TX_P GND', (19.5, 41.5), 0.069, 'PESD5V0U1UL,315', side="F")
add("D79", 'PESD5V0U1UL', "Diode_SMD:D_SOD-882", 'RX_N GND', (21.4, 26.4), 0.069, 'PESD5V0U1UL,315', side="F", rot=90)
add("D80", 'PESD5V0U1UL', "Diode_SMD:D_SOD-882", 'RX_P GND', (16, 24.25), 0.069, 'PESD5V0U1UL,315', side="F")
r(53, '510', 'ETH_3V3', 'LED_G_A', 3.5, 37.7, side="F", rot=90)
r(54, '510', 'ETH_3V3', 'LED_Y_A', 4.5, 20.5, side="F", rot=90)
add("C55", '1n / 2kV', "Capacitor_SMD:C_1812_4532Metric", 'CHASSIS GND', (3.1, 14), 0.32, 'GRM43DR73D102KW01L', side="F", rot=90)
add("R55", '1M HV', "Resistor_SMD:R_2512_6332Metric", 'CHASSIS GND', (7.5, 14), 0.19, 'CRHV2512AF1M00FKE5', side="F", rot=90)
