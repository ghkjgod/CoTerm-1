"""Readable functional groups for the Ethernet schematic, on the same 1.27 mm grid as Rev A."""
def ethernet_page(entries,api):
    uid,q,prop,eff,label,text=api
    by_ref={p.ref:(p,sym,pins,h) for p,sym,pins,h in entries}
    out=[text("SPI3 Ethernet   /   DM9051NP",15.24,16.51,2.8)]
    def component(ref,x,y):
        p,sym,pins,h=by_ref.pop(ref);sy=y-h-3.81
        path="/"+uid("root")+"/"+uid("sheet/Ethernet")
        out.append(f'(symbol(lib_id "CoTerm:{sym}")(at {x:.3f} {y:.3f} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid {uid(ref)})'+
                   prop("Reference",ref,x,sy)+prop("Value",p.value,x,sy+2.54)+prop("Footprint",p.fp,show=False)+prop("MPN",p.mpn,show=False)+
                   f'(instances(project "CoTerm-1_RevB"(path "{path}"(reference "{ref}")(unit 1)))))')
        for n,dx,dy,right in pins:
            if p.pins[n]:out.append(label(p.pins[n],x+dx,y-dy,right,ref+"."+n))
            elif p.types.get(n)!="no_connect":out.append(f'(no_connect(at {x+dx:.3f} {y-dy:.3f})(uuid {uid(ref+"."+n)}))')
    component("U9",54.61,67.31);component("J9",152.4,66.04)
    for ref,x,y in [('R53',246.38,53.34),('R54',246.38,73.66),('R55',350.52,53.34),('C55',350.52,73.66)]:component(ref,x,y)
    for x,title in [(17.78,'Controller and strap pins'),(120.65,'Integrated magnetics'),(215.9,'LED current'),(312.42,'Shield to system ground')]:
        out.append(text(title,x,32,1.65))
    for x,title,refs in [(53.34,'MDI termination and TVS','R48 R49 R50 R51 D77 D78 D79 D80'),(152.4,'Filtered supply and bypass','FB1 C37 C38 C39 C40 C41 C42 C43 C44'),(246.38,'25 MHz oscillator and bias','Y1 R45 C48 C49 R44'),(350.52,'POR, chip select and IRQ polarity','R46 C50 C51 R47 R52')]:
        out.append(text(title,x-33,108,1.7))
        for n,ref in enumerate(refs.split()):component(ref,x,121.92+n*15.24)
    assert not by_ref
    for y,s in [(217.17,"AV18_RX and AV18_TX are separate 1.8 V regulator outputs."),
                (224.79,"Each supplies its MDI pair and corresponding primary center tap."),
                (237.49,"EECK high selects active-low INT at reset. The stock MAC driver"),
                (245.11,"writes INTCR = 0x00 and services rising edges on GPIO48.")]:
        out.append(text(s,216.0,y,1.22))
    # The downstream side of the suppression bead is a legitimate supply source.
    x,y=377.19,91.44
    out.append(f'(symbol(lib_id "power:PWR_FLAG")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid("flagETH_3V3")})'+prop("Reference","#FLG06",show=False)+prop("Value","PWR_FLAG",x,y-4)+f'(instances(project "CoTerm-1_RevB"(path "/{uid("root")}/{uid("sheet/Ethernet")}"(reference "#FLG06")(unit 1)))))'+label("ETH_3V3",x,y,True,"flagnetETH_3V3"))
    return ''.join(out)
