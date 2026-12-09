# Rev B enclosure CAD

All files use millimeters in a shared assembly coordinate system. The PCB upper-left corner is XY (0, 0), Y increases toward the keyboard, and Z = 0 is front copper. The rear copper lies at Z = −1.60. The STEP exports preserve solid bodies. The binary STLs use the same assembled coordinates and VRML adds material previews, including an orange actuator and smoked door.

| Geometry | Nominal dimension |
|---|---:|
| Shell perimeter | 128 × 149 mm, R6 |
| Battery section | 26.95 mm overall, 19.60 mm above rear copper |
| Lower grip | 18.00 mm overall |
| Keyboard pocket | 1.45 mm down to the PCB |
| Dome and overlay peak | 1.35 mm above the PCB, with an 18 mm spacebar |
| Front shell bosses | Four M2.5 insert seats above H1–H4 |
| Rear door | Four Ø2.72 mm passages, Ø5.04 mm head seats and chassis relief for captive retainers |

The display seat targets a thin 3.85 mm module stack. The PCB rendering shows a 5.99 mm reference display. Change the display stack and upper front Z together before fitting that module. Use the PCB STEP as the independent carrier reference when reviewing tolerances. Mounting holes H5/H6 retain the modem fastening locations. SW58 is clocked outward at its existing (2.5, 82) mounting center. The nominal actuator approaches its plunger with 0.13 mm rest clearance for the selected 0.30 mm travel part. Prototype the complete travel and adjust the actuator stop for actual switch tolerances. The door uses M2.5 countersunk screws with reduced shanks and separate retainers. The 3.9 mm recesses in the chassis leave room for compatible retaining clips. [Panasonic EVQ-PUJ02K](https://na.industrial.panasonic.com/products/switches-encoders-interface-devices/switches/lineup/light-touch-tactile-switches/series/79279/model/79362)

## Regenerate

From the repository root, use Python 3.13 or a compatible environment with an Open CASCADE wheel. Regenerate the PCB placement CSV via the electrical export before rebuilding enclosure parts.

```powershell
py -3.13 -m venv "$env:TEMP/coterm-revb-cad-venv"
$cadPython = "$env:TEMP/coterm-revb-cad-venv/Scripts/python.exe"
& $cadPython -m pip install -r hardware_rev_b/mechanical_cad/requirements.txt
& $cadPython -B hardware_rev_b/design/enclosure_cad.py
```

[enclosure.json](enclosure.json) defines the case dimensions, cutout sizes and offsets, boss positions, and stack. The generator imports the key centers and the 18 mm spacebar dimension from circuit.py. It verifies the mating connectors against the exported positions and checks each opening with a clearance gauge solid. It reopens each STEP, compares volumes and bounds, checks the matching STL for watertight, consistently oriented faces, and calculates pairwise enclosure part overlap.

[Parts and assembly](../exports/enclosure/) · [Drawing](../exports/enclosure/enclosure_orthographic.svg) · [Geometry validation](../exports/enclosure/enclosure_validation.json)
