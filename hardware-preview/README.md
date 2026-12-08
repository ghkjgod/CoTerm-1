# CoTerm-1 Rev A | Open hardware

CoTerm-1 is a handheld SSH terminal with a 4-inch landscape display, a 55-key keyboard and a push-to-talk microphone. The base kit includes the battery holder, USB-mode WWAN socket and Nano-SIM socket. The owner supplies the 18650 cell, regional radio, SIM and matching antennas. The terminal is designed to boot from USB-C with both removable modules absent.

**Release status — engineering prototype.** See [verification and release status](verification.md) for actual KiCad results, outstanding checks and the disposition of the CAM files. The render is a mechanical fit illustration. Electrical performance, enclosure fit and final-product certification require hardware samples.

[KiCad project](kicad/CoTerm-1.kicad_pro) · [Schematic PDF](exports/schematic.pdf) · [Four-layer PCB](kicad/CoTerm-1.kicad_pcb) · [BOM with cost extensions](BOM.csv) · [GPIO, FFC and scan-code tables](interfaces.md)

KiCad 10.0.6 reports **0 ERC errors, 0 ERC warnings, 0 DRC violations, 0 unconnected pads and 0 schematic/board differences** on the 122 × 143 mm board. [ERC report](exports/erc.rpt) · [DRC report](exports/drc.rpt) · [CAM preview](exports/gerber_preview)

[Rendered front](exports/pcb_front.png) · [Rendered rear](exports/pcb_back.png) · [Front copper and legend](exports/pcb_front.svg) · [Rear copper and legend](exports/pcb_back.svg) · [Schematic SVGs](exports/sheets)

## Architecture

```mermaid
flowchart LR
    USB["USB-C 5 V / Rd on both CC pins"] --> BQ["BQ25895 power path + ADC"]
    CELL["Removable 1S 18650"] <--> PROT["Reverse insertion FET + DW01 and discharge/charge FETs"]
    PROT <--> BQ
    BQ --> SYS["VSYS"]
    SYS --> CORE["TPS63060 / 3.3 V"]
    SYS --> RF["LTC3119 / switched 3.8 V"]
    CORE --> MCU["ESP32-S3-WROOM-1-N16R8"]
    MCU -- "SPI + PWM" --> LCD["14-pin FFC / 480 × 320 ST7796S"]
    MCU -- "I²C" --> TOUCH["Optional capacitive touch"]
    MCU -- "I²C + IRQ" --> KEY["TCA8418 / 55 keys + steering diodes"]
    MCU -- "SDMMC 1-bit" --> SD["Side microSD"]
    MIC["Top-port opening + bottom-port I²S MEMS"] --> MCU
    MCU -- "USB FS" --> MUX["FSUSB42"]
    MUX <--> USB
    MUX <--> SLOT["Dedicated 52-pin USB WWAN slot"]
    RF --> SLOT
    SLOT <--> SIM["Nano-SIM, protected contacts"]
```

U5 uses the module's printed Wi-Fi/BLE antenna. Its footprint carries an all-copper antenna keepout. The upper LTE FPC antenna reservation is separate. The LTE coax plugs into the **radio card's** RF connector. Antenna type, gain, cable and spacing must follow the installed radio's integration instructions. Final host EMC, simultaneous-radio exposure, labeling and regional obligations remain with the product integrator. [Espressif hardware guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) · [Espressif module catalogue](https://www.espressif.com/en/products/modules/esp32/datasheet)

## Source tree and board orientation

| Location | Contents |
|---|---|
| `kicad/` | Native editable project, twelve schematic pages, four-layer board, project-local symbols, SIM footprint and mechanical models |
| `design/` | Component/pin definitions, schematic and PCB construction, routing helpers, keyboard artwork and cost calculations |
| `exports/` | Schematic, layered board views, board renders, ERC/DRC reports and manufacturing preview |
| `BOM.csv` | Base materials and separately identified BYO items, USD per item and extended cost per unit |
| `interfaces.md` | Every module pad, key event, modifier layer, display pin and WWAN control |
| `LICENSE.txt` | CERN Open Hardware Licence Version 2 — Strongly Reciprocal |

Coordinates in the source are millimetres viewed from the front. Board size is **122 × 143 mm**. At the rear the 18650 holder appears on the left, the MCU on the upper right, and the full-size 50.95 × 30 mm WWAN card on the lower right. The two screws on the far end of the card use separate spacers. J6 is accessible with the rear door open. The side rail carries the USB-C, microSD, PTT and power slide. USB and SD connector openings should be checked with production cable overmoulds and a card insertion gauge.

## Keyboard and display

![55-key keyboard](exports/keyboard.svg)

The five physical rows have 12, 11, 11, 11 and 10 switches. The last row uses an 18 mm central spacebar envelope. Five keys beyond the first ten columns of physical rows are wired to electrical row 5. The TCA8418 scans a **6 × 10** matrix. Each BAT54WS conducts from the switch toward the active column. Modifiers have independent press and release events. There is one Enter key and a dedicated Esc, Tab, Backspace and four-way cursor cluster. [TI keypad controller](https://www.ti.com/lit/ds/symlink/tca8418.pdf) · [Complete key definitions](interfaces.md)

J7 matches the **14-pin, 0.5 mm FFC** P2 interface on the LCDWIKI MSP4031 reference assembly. J7.8 drives its backlight control through Q7. A high GPIO turns Q7 on and darkens the display. Use inverted PWM. The panel is write-only on this carrier. J7 also carries FT6336U control. J8 supports an alternate touch harness. The reference module data sheet specifies a 12 o'clock viewing direction. **The production IPS requirement and headerless thickness are open supplier qualifications.** Obtain a pin-compatible IPS sample and measure it before locking the enclosure or publishing an IPS claim. [Display pinout](https://www.lcdwiki.com/4.0inch_Capacitive_SPI_Module_ST7796) · [Manufacturer schematic](https://www.lcdwiki.com/res/MSP4030_MSP4031/4.0inch_SPI_Module_MSP4030_MSP4031_Schematic.pdf)

The Knowles SPH0645LM4H-B is a standard I²S MEMS microphone. A PCB acoustic hole connects its bottom inlet to the top bezel channel. Use a perimeter gasket, keep solder flux out of the port and check the finished voice path with the case closed. The panel, keytops, PTT actuator, Mini Card socket and SIM shell in the render are envelope models; their production tooling is pending.

## Power path and source limits

VBUS feeds the BQ25895 through its internal input switch. SYS starts from VBUS without a battery. The slide switches the core regulator's enable input; the cell and charger currents bypass the mechanical switch. Q6 defaults to charge disabled. Firmware must read the CC advertisement with the GPIO1/2 ADCs, set input current, VINDPM, cell current and termination voltage, disable HVDCP/OTG and manage the watchdog before enabling charge. Both Rd resistors are 5.1 kΩ. Use conservative USB limits until source capability is known. A weak legacy port cannot supply every radio load. [TI BQ25895 power path](https://www.ti.com/product/BQ25895)

U3 uses a buck-boost topology to maintain 3.3 V through the part of a cell discharge below 3.3 V. The 560 kΩ / 100 kΩ feedback divider sets 3.30 V from the 0.5 V reference. The design allocation is 1.5 A subject to low-cell and thermal qualification. U4 uses an independent LTC3119 four-switch converter. Its 374 kΩ / 100 kΩ divider targets about 3.79 V. Two 100 µF polymer capacitors, one 470 µF polymer and local ceramics support the slot. GPIO21 defaults low. Shutdown has finite semiconductor leakage; the engineering target is a discharged slot with the radio absent or switched off. [TI TPS63060](https://www.ti.com/product/TPS63060) · [ADI LTC3119](https://www.analog.com/media/en/technical-documentation/data-sheets/3119fb.pdf)

| Operating case | Assumptions for sizing | Estimated input demand |
|---|---|---|
| USB only, base SKU | Core 3.3 V × 0.70 A, core conversion 90%, USB path 90% | 0.57 A at 5 V; budget a 5 V / 1.5 A supply for startup and SD/Wi-Fi load |
| 2 A radio transmission | 3.8 V × 2 A + core 2.31 W, both converters 90%, USB path 90% | 2.45 A at 5 V with charging paused |
| 2.5 A radio peak | Same active core, 9.50 W radio | 2.92 A at 5 V before cable loss; allow cell supplement |
| 3 A radio peak | Same active core, 11.40 W radio | 3.39 A at 5 V; fitted cell supplies the shortfall on a 3 A source |
| Battery only, 3 A radio peak | 3.4 V loaded cell, 90% conversion | 4.48 A drawn from the cell before protection/contact losses |
| Rail rating upper bound | Core at 1.5 A and radio at 3 A | 16.35 W output; use this as a combined stress test, not a USB-only promise |

670 µF supplies 2 A for only about 67 µs at a 200 mV droop (`t = C × ΔV / I`). Bulk capacitance covers the converter's control response. It cannot carry an entire radio burst. Measure voltage at J5 during 0.1 A → 2/2.5/3 A steps at low cell, charger attach/detach and worst cable resistance. Measure capacitor ESR drop, loop stability, copper heating and protection trip margin. Start tests with a current-limited source and programmable battery emulator. Qualify reversed cell insertion both with USB present and with USB absent before a live cell test.

BT1 is a Keystone 1042, body **77.05 × 20.65 mm**; the two solder toes extend beyond the body. Q1, Q2 and Q3 implement a polarity-sensitive low-side disconnect. U1 and Q4/Q5 provide overvoltage, undervoltage and overcurrent isolation. TH1 is a 10 kΩ cell-wall probe connected at J1; mechanically retain it against the cell. The BQ25895 TS divider supervises charging. Read the ADC battery voltage over I²C. A bare **single rechargeable 4.20 V Li-ion cell** of qualified length and discharge rating is required. Test the protection timing over resistor, MOSFET and cell tolerances. [Keystone drawing](https://www.farnell.com/datasheets/1926472.pdf) · [ADI reverse insertion application note](https://www.analog.com/en/resources/app-notes/an-171.html)

## USB switching and card qualification

The FSUSB42 powers up in the USB-C position through R22. Resetting into the ROM downloader returns GPIO18 to high impedance. Confirm on a scope that D+/D− switch back to the connector during reset. UART0 remains available on J2 throughout radio operation. To enter modem mode, stop the USB device stack, select the modem, enable its rail, wait for power monitor and enumerate it using the S3 full-speed host. For graceful shutdown assert `MODEM_OFF`, send the radio's shutdown command, wait for `PWRMON_N` to release, then disable U4 and return the mux. SIM power must come from the card. [FSUSB42 truth table](https://www.onsemi.com/pdf/datasheet/fsusb42-d.pdf) · [Telit LE910Cx Mini PCIe hardware guide](https://device.report/m/a8873c5438eb61d20459d1604fced775c08dad996ce8a6b5c5dc6dc123e930f0)

The dedicated WWAN slot is silk-marked **3.8 V**. U8 supplies 3.3 V to pin 24 from the switched modem rail. Pins 2, 39, 41 and 52 receive 3.79 V. Telit regional Mini Card variants are procurement candidates. Obtain the exact card revision, power table, pin-24 I/O supply requirement, network bands, USB composition and operator approvals before advertising support. Quectel EC25/EG25-G Mini PCIe cards specify 3.0–3.6 V. They are incompatible with this population. A 3.3 V rework/alternate feedback population would require a separate SKU marking and qualification. [Quectel Mini PCIe hardware guide](https://quectel.com/content/uploads/2021/03/Quectel_EG25-G_Mini_PCIe_Hardware_Design_V1.3.pdf)

## Mechanical stack

| Rear-to-front section through the cell | Allowance |
|---|---:|
| Rear door plus removal clearance | 1.45 mm |
| Cell and holder above rear copper | 19.6 mm design allowance; measure with the selected cell |
| Main PCB | 1.60 mm |
| Bond line, bare thin display stack and front clearance | 3.85 mm target |
| Front protective lip | 0.45 mm |
| **Thin-panel nominal assembly** | **26.95 mm** |

The **25–27 mm target** requires a thin display assembly. The header-equipped MSP4031 reference board is 14.8 mm deep including its header. Even the 5.99 mm headerless display envelope used for the render gives about **29.1 mm** at this section. The production panel cross section, FFC bend radius, battery-door latch and keycap travel need a tolerance drawing and fitted samples. The render does not establish a 27 mm production thickness. [Reference display drawing](https://www.lcdwiki.com/res/MSP4030_MSP4031/4.0inch_SPI_Module_MSP4031_Size.pdf)

## Cost basis

| USD per unit | 100 | 500 | 1000 |
|---|---:|---:|---:|
| Populated component lines before PCB, LCD and mechanical kit | 51.63 | 45.95 | 42.33 |
| **Base materials including PCB, LCD, NTC harness, case, keys and hardware** | **96.25** | **80.68** | **72.46** |

These are design allowances, before quotation. Each CSV line contains a per-item price and the quantity-extended contribution for each lot size. Sum the three extended columns for `SKU=BASE`. Optional items have independent informational prices. The PCB price includes an allowance for resin-filled, copper-capped via-in-pad construction. The model uses explicit allowances for the purchased display and custom mechanisms and lot reductions for electronic components. Labor, yield loss, assembly/test, tooling, logistics, taxes, certification and Crowd Supply fees are outside the materials total. As a public price cross-check, a distributor lists the MCU at €4.373 at 100; currencies and purchasing terms differ. [MCU distributor listing](https://www.digikey.be/en/products/detail/espressif-systems/ESP32-S3-WROOM-1-N16R8/16162642)

## License

Original carrier design, original CAD data, drawings and generation sources are released under **CERN-OHL-S-2.0**. Preserve the notices and make corresponding source available when conveying a covered product. Stock KiCad library footprints and models carry their upstream license and design-file exception. Datasheets, module firmware and manufacturer certifications remain with their respective owners. [License text](LICENSE.txt) · [KiCad library license](https://www.kicad.org/libraries/license/)

<!-- pin and keyboard tables from interfaces.py -->

## ESP32-S3-WROOM-1-N16R8

| Module pad | Espressif signal | Rev A net | Hardware / firmware contract |
|---:|---|---|---|
| 1 | GND | GND | Ground including exposed pad 41. |
| 2 | 3V3 | 3V3 | U3 system rail. |
| 3 | EN | EN | 10 kΩ pull-up and 1 µF POR; RESET pulls low. |
| 4 | IO4 | CHG_CTL | High enables Q6 after charger configuration; external 100 kΩ defaults low. |
| 5 | IO5 | PTT_N | Physical press pulls low through 1 kΩ; 10 kΩ / 100 nF release filter. |
| 6 | IO6 | KEY_IRQ | Active-low open drain; drain TCA8418 FIFO until empty. |
| 7 | IO7 | SCL | Shared I²C clock; 2.2 kΩ pull-up. |
| 8 | IO15 | SD_CLK | SDMMC slot, 1-bit mode. |
| 9 | IO16 | SD_CMD | SDMMC slot, 1-bit mode. |
| 10 | IO17 | SD_D0 | SDMMC slot, 1-bit mode. |
| 11 | IO18 | USB_SEL | Low = receptacle / device. High = modem / host. |
| 12 | IO8 | SDA | Shared I²C data; 2.2 kΩ pull-up. |
| 13 | USB_D- | USB_N | GPIO19, native USB D−. |
| 14 | USB_D+ | USB_P | GPIO20, native USB D+. |
| 15 | IO3 | NC | Strapping pin, left at module default. |
| 16 | IO46 | NC | Strapping pin, left at module default. |
| 17 | IO9 | LCD_CS | SPI panel, 3.3 V logic. |
| 18 | IO10 | LCD_DC | SPI panel, 3.3 V logic. |
| 19 | IO11 | LCD_MOSI | SPI panel, 3.3 V logic. |
| 20 | IO12 | LCD_CLK | SPI panel, 3.3 V logic. |
| 21 | IO13 | LCD_RST | SPI panel, 3.3 V logic. |
| 22 | IO14 | BL_PWM | Common-source MOSFET pulls LED control low; LOW = illumination on. Invert PWM duty. |
| 23 | IO21 | LTE_EN | Pulled low; enable the buck-boost after source-budget check. |
| 24 | IO47 | MODEM_OFF | Assert high to pull slot W_DISABLE_N low through Q8. |
| 25 | IO48 | PWRMON_N | Low indicates active modem 1.8 V PWRMON via Q9. |
| 26 | IO45 | NC | Strapping pin, left at module default. |
| 27 | IO0 | BOOT_N | GPIO0 strap. Hold BOOT while tapping RESET for USB download. |
| 28 | IO35 | NC | Module PSRAM reservation. |
| 29 | IO36 | NC | Module PSRAM reservation. |
| 30 | IO37 | NC | Module PSRAM reservation. |
| 31 | IO38 | MIC_CLK | I²S standard, mono left slot. |
| 32 | IO39 | MIC_WS | I²S standard, mono left slot. |
| 33 | IO40 | MIC_DATA | I²S standard, mono left slot. |
| 34 | IO41 | TP_RST | Optional capacitive touch. |
| 35 | IO42 | TP_IRQ | Optional capacitive touch. |
| 36 | RXD0 | UART_RX | UART0 RX; connect debugger TX, common GND. |
| 37 | TXD0 | UART_TX | UART0 TX; connect debugger RX, 3.3 V levels. |
| 38 | IO2 | CC2 | ADC1 measures the opposite CC orientation. Input only. |
| 39 | IO1 | CC1 | ADC1 measures source advertisement against Rd. Input only. |
| 40 | GND | GND | Ground including exposed pad 41. |
| 41 | GND | GND | Ground including exposed pad 41. |

GPIO22–25 have no external GPIO on this SoC. The module memory interface and other unbonded pads have no carrier connection. MCU module-pad numbers above are physical pad identifiers.

## Keyboard

![Physical keyboard and wide spacebar](exports/keyboard.svg)

TCA8418 at 7-bit address 0x34 uses R0–R5 and C0–C9. Configure KP_GPIO1 = 0x3F, KP_GPIO2 = 0xFF and KP_GPIO3 = 0x03. Use key-event bits 6:0 as the decimal code. Bit 7 denotes press. Drain releases as well as presses. One diode per key supports concurrent modifier chords.

| Ref | Legend | Row | Col | Event | Unmodified | Shift | Fn |
|---|---|---:|---:|---:|---|---|---|
| SW1 | Esc | 0 | 0 | 1 | 0x1B | same | base |
| SW2 | 1 | 0 | 1 | 2 | 1 | ! | F1 |
| SW3 | 2 | 0 | 2 | 3 | 2 | @ | F2 |
| SW4 | 3 | 0 | 3 | 4 | 3 | # | F3 |
| SW5 | 4 | 0 | 4 | 5 | 4 | $ | F4 |
| SW6 | 5 | 0 | 5 | 6 | 5 | % | F5 |
| SW7 | 6 | 0 | 6 | 7 | 6 | ^ | F6 |
| SW8 | 7 | 0 | 7 | 8 | 7 | & | F7 |
| SW9 | 8 | 0 | 8 | 9 | 8 | * | F8 |
| SW10 | 9 | 0 | 9 | 10 | 9 | ( | F9 |
| SW11 | 0 | 5 | 0 | 51 | 0 | ) | F10 |
| SW12 | Bksp | 5 | 1 | 52 | 0x7F | same | Delete |
| SW13 | Tab | 1 | 0 | 11 | 0x09 | same | AI/TTY focus |
| SW14 | Q | 1 | 1 | 12 | q | Q | base |
| SW15 | W | 1 | 2 | 13 | w | W | base |
| SW16 | E | 1 | 3 | 14 | e | E | base |
| SW17 | R | 1 | 4 | 15 | r | R | base |
| SW18 | T | 1 | 5 | 16 | t | T | base |
| SW19 | Y | 1 | 6 | 17 | y | Y | base |
| SW20 | U | 1 | 7 | 18 | u | U | base |
| SW21 | I | 1 | 8 | 19 | i | I | base |
| SW22 | O | 1 | 9 | 20 | o | O | base |
| SW23 | P | 5 | 2 | 53 | p | P | " |
| SW24 | Ctrl | 2 | 0 | 21 | ctrl | same | base |
| SW25 | A | 2 | 1 | 22 | a | A | base |
| SW26 | S | 2 | 2 | 23 | s | S | base |
| SW27 | D | 2 | 3 | 24 | d | D | base |
| SW28 | F | 2 | 4 | 25 | f | F | base |
| SW29 | G | 2 | 5 | 26 | g | G | base |
| SW30 | H | 2 | 6 | 27 | h | H | base |
| SW31 | J | 2 | 7 | 28 | j | J | { |
| SW32 | K | 2 | 8 | 29 | k | K | } |
| SW33 | L | 2 | 9 | 30 | l | L | + |
| SW34 | Enter | 5 | 3 | 54 | 0x0D | same | base |
| SW35 | Shift | 3 | 0 | 31 | shift | same | base |
| SW36 | Z | 3 | 1 | 32 | z | Z | base |
| SW37 | X | 3 | 2 | 33 | x | X | base |
| SW38 | C | 3 | 3 | 34 | c | C | base |
| SW39 | V | 3 | 4 | 35 | v | V | base |
| SW40 | B | 3 | 5 | 36 | b | B | base |
| SW41 | N | 3 | 6 | 37 | n | N | base |
| SW42 | M | 3 | 7 | 38 | m | M | base |
| SW43 | , | 3 | 8 | 39 | , | < | [ |
| SW44 | . | 3 | 9 | 40 | . | > | ] |
| SW45 | Up | 5 | 4 | 55 | ESC [ A | same | Page Up |
| SW46 | Fn | 4 | 0 | 41 | fn | same | base |
| SW47 | Alt | 4 | 1 | 42 | alt | same | base |
| SW48 | Grave | 4 | 2 | 43 | 0x60 | ~ | &#124; |
| SW49 | Minus | 4 | 3 | 44 | - | _ | = |
| SW50 | Space | 4 | 4 | 45 | 0x20 | same | IME toggle |
| SW51 | Slash | 4 | 5 | 46 | / | ? | \\ |
| SW52 | Semi | 4 | 6 | 47 | ; | : | ' |
| SW53 | Left | 4 | 7 | 48 | ESC [ D | same | Home |
| SW54 | Down | 4 | 8 | 49 | ESC [ B | same | Page Down |
| SW55 | Right | 4 | 9 | 50 | ESC [ C | same | End |

Ctrl + A…Z emits 0x01…0x1A. Alt prefixes ESC. Shift uppercases ASCII letters. Fn and modifiers are held state; PTT uses its independent GPIO. These are Rev A firmware bindings for the shared core integration.

## Cable and expansion interfaces

J2 UART pin 1 TX, pin 2 RX, pin 3 ground. The USB-C connector carries USB 2.0 device data. Its VBUS remains a sink in both mux positions. The ESP switches only its D pair to the powered modem for host operation.

| J7 pin | LCD module P2 signal |
|---:|---|
| 1 | 3V3 |
| 2 | GND |
| 3 | LCD_CS |
| 4 | LCD_RST |
| 5 | LCD_DC |
| 6 | LCD_MOSI |
| 7 | LCD_CLK |
| 8 | PANEL_LED |
| 9 | NC (display readback) |
| 10 | SCL |
| 11 | TP_RST |
| 12 | SDA |
| 13 | TP_IRQ |
| 14 | 3V3 |

J7 is a 0.5 mm contact-pitch FFC interface. Confirm cable contact face and pin-1 continuity before mating the module. J8 provides an alternate six-way touch harness in order 3V3, GND, SDA, SCL, RESET, IRQ. Populate only one touch controller on the shared address. The LCD carries its own unused SD socket; J7.14 holds its chip select high.

The user-facing microSD slot is J4. Pull-ups on CMD and DAT0–3 preserve SD power-up behavior in 1-bit mode. CLK has a shunt ESD clamp. Start at identification frequency and validate the fastest reliable SD clock on hardware.

J5 routes USB D−/D+ on 36/38. SIM VCC/IO/CLK/RST are on 8/10/12/14. J6 receives the card-generated 1.8/3 V SIM rail; keep MCU rails off the SIM contacts. GPIO47 pulls slot pin 20 low through Q8. GPIO48 reads the inverted power monitor from pin 28. The 3.8 V slot is dedicated to qualified WWAN cards. Never insert an SSD, Wi-Fi card or general Mini PCIe card.

Write source-budget and charger settings before enabling Q6. Read BQ25895 VBAT and SYS ADC registers for battery voltage and input/battery status. An estimate based on voltage under load is approximate; charge counting would require a different gauge.

U8 derives the switched 3.3 V I/O supply for J5 pin 24 from V_LTE. J5 pins 2, 39, 41 and 52 carry the 3.79 V main supply. Both rails follow the modem enable.
