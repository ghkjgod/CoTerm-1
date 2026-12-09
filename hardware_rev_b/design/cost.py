"""USD planning BOM. Prices per individual item, extended costs per finished unit."""
from circuit import *
from collections import defaultdict
import csv
groups=defaultdict(list)
for p in parts:
    if p.fp==DOME:
        continue
    key=p.mpn,p.fp,p.usd
    groups[key].append(p)
rows=[]
def put(sku,refs,description,package,qty,mpn,prices,source):
    rows.append([sku,refs,description,package,qty,mpn,*[f"{p:.4f}" for p in prices],
                 *[f"{qty*p:.4f}" for p in prices],source])
for (mpn,fp,base),items in groups.items():
    vals=list(dict.fromkeys(p.value for p in items))
    tier=tuple(round(base*n,4) for n in (1,.89,.82))
    put("BASE",", ".join(p.ref for p in items)," / ".join(vals),fp,len(items),mpn,tier,"Design allowance, USD; RFQ pending")
extra=[
("LCD1","4 in ST7796S/FT6336U display, headerless","108 x 60.88 mm module",1,"MSP4031 headerless RFQ",(17.3,15.6,14.1)),
("CB1","14-way FFC, contact orientation matched on assembly","0.5 mm pitch",1,"Molex Premo-Flex 15266 series; length per sample",(.55,.42,.37)),
("TH1","Cell-wall probe, secured against cylindrical cell","Insulated 10k probe with mating PH plug",1,"103AT-2 + PHR-2 + crimp harness",(.92,.76,.65)),
("PCB1","Four-layer ENIG, 1.6 mm, 1 oz; filled and capped via-in-pad, impedance coupon","122 x 143 mm",1,"CoTerm-1 Rev B board drawing",(7.8,5.4,4.4)),
("CASE1","Case shells, removable door and orange PTT actuator","PC/ABS, budgetary",1,"CoTerm custom enclosure; tooling excluded",(10.4,6.9,5.8)),
("DOMEMAT1","55-key stainless snap-dome and 3M PSA array, 0.35 mm; embossed matte PET graphic overlay, 0.85 mm nominal web plus up to 0.15 mm emboss","Laminated dome array + graphic overlay",1,"Custom CoTerm dome array and graphic overlay RFQ",(3.2,2.35,1.85)),
("HW1","Display spacer, bezel gasket, screws, two modem spacers and shell inserts","Hardware set",1,"Custom hardware kit; match standoff to connector",(1.45,1.1,.96))]
for ref,dsc,fp,n,pn,price in extra:put("BASE",ref,dsc,fp,n,pn,price,"Pre-RFQ planning estimate; sample qualification required")
for ref,dsc,fp,pn,price in [
    ("CELL1","Removable single cell, bare flat-top, 4.20 V full charge","18650","Molicel INR-18650-P28A",4.5),
    ("LTE-NA","North America candidate; verify carrier/USB composition","Full-size USB Mini Card","Telit LE910C1-NA mPCIe",68),
    ("LTE-EU","EMEA candidate; verify regional SKU supply table","Full-size USB Mini Card","Telit LE910C1-EU mPCIe",65),
    ("ANT1","Choose antenna/cable and diversity provision to match installed radio","50 ohm FPC / U.FL","Modem-approved regional antenna set",6.5)]:
    put("BYO",ref,dsc,fp,1,pn,(price,price,price),"User-supplied; budget only; excluded from base totals")
headers=["SKU","References","Description","Footprint_or_form","Qty_per_unit","MPN_or_RFQ","Unit_USD_100","Unit_USD_500","Unit_USD_1000","Ext_USD_100","Ext_USD_500","Ext_USD_1000","Basis"]
for typ in ["board_parts","base"]:
    targets=[r for r in rows if r[0]=="BASE" and (typ=="base" or r[1] not in {x[0] for x in extra})]
    print(typ,[round(sum(float(row[i]) for row in targets),2) for i in (9,10,11)])

from decimal import Decimal
with (ROOT/"design/rev_a_cost_basis.csv").open(encoding="utf-8-sig") as f:
    baseline=list(csv.DictReader(f))
def group_key(sku,refs,mpn):
    return sku,("PCB1" if refs=="PCB1" else mpn)
old={group_key(x["SKU"],x["References"],x["MPN_or_RFQ"]):x for x in baseline}
cols=["RevA_refs","Added_refs","Removed_refs","Delta_USD_100","Delta_USD_500","Delta_USD_1000"]
def refs(s):return set(s.split(", ")) if s else set()
def comparison(row,prior):
    oldrefs=prior["References"] if prior else ""
    a,b=refs(oldrefs),refs(row[1])
    diffs=[Decimal(row[j])-(Decimal(prior["Ext_USD_"+n]) if prior else 0) for j,n in [(9,"100"),(10,"500"),(11,"1000")]]
    return [*row,oldrefs,", ".join(sorted(b-a)),", ".join(sorted(a-b)),*[f"{d:.4f}" for d in diffs]]
compared=[]
for row in rows:
    compared.append(comparison(row,old.pop(group_key(row[0],row[1],row[5]),None)))
for prior in old.values():
    row=["BASE","",prior["Description"],prior["Footprint_or_form"],0,prior["MPN_or_RFQ"],*["0.0000"]*6,"Removed since Rev A"]
    compared.append(comparison(row,prior))
with (ROOT/"BOM.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f);w.writerow(headers+cols);w.writerows(compared)
for lot in (0,1,2):
    data=[row for row in compared if row[0]=="BASE"]
    gross=sum(Decimal(row[16+lot]) for row in data if Decimal(row[16+lot])>0)
    removed=sum(Decimal(row[16+lot]) for row in data if Decimal(row[16+lot])<0)
    print("Net-price-line increases, decreases, delta",gross,removed,gross+removed)
