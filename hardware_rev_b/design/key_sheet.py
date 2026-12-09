"""Draw a physical key row as repeated dome-contact and steering-diode circuits."""
def key_page(group,entries,api):
    uid,q,prop,eff,label,text=api
    body=text(group+"    /    ENIG dome and rear steering diode",16,19,2.4)
    body+=text("A closed dome conducts into the active low column. Contacts are part of PCB1.",16,26,1.35)
    for i in range(0,len(entries),2):
        index=i//2
        # Three key cells per line preserve the physical left-to-right sequence.
        x,y=33.02+86.36*(index%3),50.8+33.02*(index//3)
        sw,diode=entries[i][0],entries[i+1][0]
        path="/"+uid("root")+"/"+uid("sheet/"+group)
        for part,symbol,cx,rot in [(sw,"SW",x,0),(diode,"D",x+22.86,180)]:
            in_bom="no" if part is sw else "yes"
            body+=f'(symbol(lib_id "CoTerm:{symbol}")(at {cx:.3f} {y:.3f} {rot})(unit 1)(in_bom {in_bom})(on_board yes)(dnp no)(uuid {uid(part.ref)})'
            body+=prop("Reference",part.ref,cx,y-6.35)+prop("Value",part.value,cx,y-3.81)+prop("Footprint",part.fp,show=False)+prop("MPN",part.mpn,show=False)
            body+=f'(instances(project "CoTerm-1_RevB"(path "{path}"(reference "{part.ref}")(unit 1)))))'
        left,mid,right=x+5.08,x+11.43,x+17.78
        for n,(a,b) in enumerate([((left,y),(mid,y)),((mid,y),(right,y)),((mid,y),(mid,y+5.08))]):
            body+=f'(wire(pts(xy {a[0]:.3f} {a[1]:.3f})(xy {b[0]:.3f} {b[1]:.3f}))(stroke(width 0)(type default))(uuid {uid(sw.ref+"wire"+str(n))}))'
        body+=f'(junction(at {mid:.3f} {y:.3f})(diameter 0)(color 0 0 0 0)(uuid {uid(sw.ref+"J")}))'
        body+=label(sw.pins["1"],x-5.08,y,False,sw.ref+"left")+label(sw.pins["2"],mid,y+5.08,True,sw.ref+"mid")+label(diode.pins["1"],x+27.94,y,True,diode.ref+"right")
    return body

