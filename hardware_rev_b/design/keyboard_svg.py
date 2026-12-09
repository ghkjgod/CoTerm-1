"""Render the physical 55-key layout at the published scale."""
from circuit import ROOT,matrix,key_width
from html import escape

def write():
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 122 65" width="976" height="520"><rect width="122" height="65" rx="2" fill="#14242b"/><g font-family="monospace" fill="#dee9e5">','<text x="4" y="6" font-size="2.5">CoTerm-1 / Rev B</text><text x="118" y="6" text-anchor="end" font-size="1.7">55 snap domes · front view</text>']
    for n,key,row,col,er,ec,x,y in matrix:
        cap=key_width(key)
        name={"Grave":"\x60","Minus":"-","Slash":"/","Semi":";","Bksp":"BS","Up":"^","Down":"v","Left":"<","Right":">"}.get(key,key)
        ys=y-79
        svg.append(f'<rect x="{x-cap/2}" y="{ys-3.5}" width="{cap}" height="7" rx=".8" stroke="#799593" stroke-width=".16" fill="#253a41"/><circle cx="{x}" cy="{ys}" r="2.5" fill="none" stroke="#b39a59" stroke-width=".12"/><text x="{x}" y="{ys+.7}" text-anchor="middle" font-size="2.05">{escape(name)}</text>')
    svg.append('<text x="4" y="62" font-size="1.65">Electrical key number = 10 × scan row + scan column + 1</text></g></svg>')
    (ROOT/"exports/keyboard.svg").write_text("".join(svg),encoding="utf8")

if __name__=="__main__":write()
