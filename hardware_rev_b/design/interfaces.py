"""Publish firmware-facing, physical and scan-code mappings from the CAD pin netlist."""
from circuit import *
doc=ROOT/"interfaces.md"
mcu=next(p for p in parts if p.ref=="U5")
out=["# Board interfaces", "", "## ESP32-S3-WROOM-1-N16R8", "",
     "| Module pad | Espressif signal | Rev B net | Hardware / firmware contract |","|---:|---|---|---|"]
notes={"GND":"Ground including exposed pad 41.","3V3":"U3 system rail.","EN":"10 kΩ pull-up and 1 µF POR; RESET pulls low.",
"BOOT_N":"GPIO0 strap. Hold BOOT while tapping RESET for USB download.",
"PTT_N":"Physical press pulls low through 1 kΩ; 10 kΩ / 100 nF release filter.","KEY_IRQ":"Active-low open drain; drain TCA8418 FIFO until empty.",
"SCL":"Shared I²C clock. 2.2 kΩ pull-up.","SDA":"Shared I²C data. 2.2 kΩ pull-up.",
"USB_P":"GPIO20, native USB host D+ directly to J5.38.","USB_N":"GPIO19, native USB host D− directly to J5.36.","LTE_EN":"Pulled low. Enable the buck-boost after source-budget check.",
"BL_PWM":"Common-source MOSFET pulls LED control low; LOW = illumination on. Invert PWM duty.",
"UART_TX":"UART0 TX; connect debugger RX, 3.3 V levels.","UART_RX":"UART0 RX; connect debugger TX, common GND."}
notes.update(ETH_SCLK="SPI3 SCLK, host output.",ETH_MOSI="SPI3 MOSI, host output.",ETH_MISO="SPI3 MISO, host input.",ETH_CS="SPI3 chip select, active low.",ETH_INT="DM9051NP pin 24. Rising-edge interrupt after MAC initialization.",LCD_RST="Common active-low reset for the LCD and J7 touch controller.")
for num in range(1,42):
    pin=str(num);n=mcu.pins[pin];name=mcu.names[pin];note=notes.get(n,"")
    if n is None:note="Free native GPIO." if name in ("IO18","IO47") else "Module PSRAM reservation." if name in ("IO35","IO36","IO37") else "Strapping pin, left at module default."
    if not note:
        note=next((v for prefix,v in [("LCD_","SPI panel, 3.3 V logic."),("SD_","SDMMC slot, 1-bit mode."),("MIC_","I²S standard, mono left slot."),("TP_","Optional capacitive touch.")] if n.startswith(prefix)),"")
    out.append(f"| {num} | {name} | {n or 'NC'} | {note} |")
out+=["","GPIO22–25 have no external GPIO on this SoC. The module memory interface and other unbonded pads have no carrier connection. MCU module-pad numbers above are physical pad identifiers.","","## Keyboard","","![Physical keyboard and wide spacebar](exports/keyboard.svg)","","TCA8418 at 7-bit address 0x34 uses R0–R5 and C0–C9. Configure KP_GPIO1 = 0x3F, KP_GPIO2 = 0xFF and KP_GPIO3 = 0x03. Use key-event bits 6:0 as the decimal code. Bit 7 denotes press. Drain releases as well as presses. One diode per key supports concurrent modifier chords.","","| Ref | Legend | Row | Col | Event | Unmodified | Shift | Fn |","|---|---|---:|---:|---:|---|---|---|"]
shift=dict(zip("1234567890","!@#$%^&*()"));shift.update({"Grave":"~","Minus":"_","Slash":"?","Semi":":",",":"<",".":">"})
fn={"Tab":"AI/TTY focus","Space":"IME toggle","Left":"Home","Right":"End","Up":"Page Up","Down":"Page Down","Bksp":"Delete","1":"F1","2":"F2","3":"F3","4":"F4","5":"F5","6":"F6","7":"F7","8":"F8","9":"F9","0":"F10","Minus":"=","Semi":"'","Slash":"\\\\","Grave":"|",",":"[",".":"]","J":"{","K":"}","L":"+","P":'"'}
base={"Esc":"0x1B","Tab":"0x09","Enter":"0x0D","Bksp":"0x7F","Space":"0x20","Left":"ESC [ D","Up":"ESC [ A","Down":"ESC [ B","Right":"ESC [ C","Grave":"0x60","Minus":"-","Semi":";","Slash":"/"}
for n,key,row,col,er,ec,x,y in matrix:
    out.append(f"| SW{n} | {key} | {er} | {ec} | {er*10+ec+1} | {base.get(key,key.lower())} | {shift.get(key,key if len(key)==1 else 'same')} | {fn.get(key,'base').replace('|','&#124;')} |")
out+=["","Ctrl + A…Z emits 0x01…0x1A. Alt prefixes ESC. Shift uppercases ASCII letters. Fn and modifiers are held state. PTT uses its independent GPIO.",
      "", "### Dome contact and membrane fabrication", "",
      "SW1–SW55 are PCB features on F.Cu, with mask openings only and zero F.Paste. Pad 1 is a 4.4 mm OD / 3.2 mm ID split annulus connected to the scan row. Orient each 5.0 mm four-leg dome so that all legs land on the annulus away from the lower relief gap. Pad 2 is the 1.5 mm center contact, with a dedicated K net to the matching rear BAT54WS diode. Keep the front keyboard zone at y = 89–138 mm free of components, protruding metal, ink and solder. Tent ordinary vias outside the exposed contacts. Fill, cap and planarize any via in a dome contact before ENIG. Qualify 180–200 gf and one million cycles with the selected dome, finish and adhesive.",
      "", "The 0.35 mm adhesive dome array sits under a 0.85 mm PET web with up to 0.15 mm emboss. The peak stack is 1.35 mm above the PCB and the spacebar overlay is 18 mm wide. The 1.45 mm front-shell pocket leaves 0.10 mm over the embossed key peaks.",
      "", "## USB-C UART and native USB host", "",
      "J3 D+/D− go to U10 CP2102N via PORT_P/PORT_N and the local D62/D63 clamps. D64 protects VBUS. The charger uses VBUS for power. U10 VREGIN, VDD and VIO share switched system 3V3, with C56 (4.7 µF), C57 (100 nF) and a 1 kΩ RST pull-up. R60/R61 (22.1 kΩ / 47.5 kΩ) are the USB VBUS sense divider.",
      "", "With SW60 OFF, J3 remains available for charging and U10 has no functional 3V3 supply or intended USB-to-system back-power path. The nominal bridge supply current is 0 µA. The divider alone draws roughly 72 µA from 5 V USB. Measure actual off-state leakage and 3V3 rail voltage on the prototype. With SW60 ON on battery and J3 unplugged, CP2102N USB suspend supply current is typically 195 µA (about 0.2 mA).",
      "", "U10 TXD and RXD cross to UART0 RX and TX through R58/R59 (470 Ω). J2 carries 3.3 V UART logic on pin 1 TX, pin 2 RX and pin 3 GND. Use a single active transmitter into UART_RX. Put the external TX driver in high impedance while using USB UART, and keep external inputs undriven while SW60 is OFF.",
      "", "Q10/Q11 implement Espressif DevKitC automatic download with C24 (1 µF) on EN. SW56 BOOT and SW57 RESET still provide manual entry. The host uses the stock esptool reset sequence with SW60 ON.",
      "", "| USB_DTR pin level | USB_RTS pin level | EN | BOOT_N |", "|---:|---:|---|---|",
      "| 1 | 1 | released | released |","| 0 | 0 | released | released |",
      "| 1 | 0 | low (Q10) | released |","| 0 | 1 | released | low (Q11) |",
      "", "J5 is the sole endpoint of the ESP32-S3 native USB host path. U5.13/GPIO19 → J5.36 (D−), U5.14/GPIO20 → J5.38 (D+). Use the ESP32-S3 USB host stack with the supported modem USB composition. UART0 handles console and firmware download through J3. GPIO18 and GPIO47 are free.",
      "", "[Silicon Labs CP2102N datasheet, Fig. 2.3, Fig. 2.6 and Table 3.2](https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf) · [Espressif ESP32-S3 boot mode selection](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html)",
      "", "## Cable and expansion interfaces", "", "| J7 pin | LCD module P2 signal |","|---:|---|"]
for i in range(1,15):out.append(f"| {i} | {next(p for p in parts if p.ref=='J7').pins[str(i)] or 'NC (display readback)'} |")
out+=["","J7 is a 0.5 mm contact-pitch FFC interface. Confirm cable contact face and pin-1 continuity before mating the module. J7 pins 4 and 11 share LCD_RST. Reset the panel and touch IC together, then reinitialize both. The LCD carries its own unused SD socket; J7.14 holds its chip select high.","","The user-facing microSD slot is J4. Pull-ups on CMD and DAT0–3 preserve SD power-up behavior in 1-bit mode. CLK has a shunt ESD clamp. Start at identification frequency and validate the fastest reliable SD clock on hardware.","","J5 routes USB D−/D+ on 36/38. SIM VCC/IO/CLK/RST are on 8/10/12/14. J6 receives the card-generated 1.8/3 V SIM rail; keep MCU rails off the SIM contacts. R43 pulls W_DISABLE_N (pin 20) to the switched 3.3 V on pin 24. Pin 28 is unused. Send the radio-specific orderly shutdown AT command, observe the USB disconnect and required shutdown interval, then pull LTE_EN low. The 3.8 V slot is dedicated to qualified WWAN cards. Never insert an SSD, Wi-Fi card or general Mini PCIe card.","","CE is tied low. CHG_CONFIG controls charging over I?C. Charging can begin with chip defaults before firmware runs or after watchdog reset. Read BQ25895 VBAT and SYS ADC registers for battery voltage and input/battery status. An estimate based on voltage under load is approximate; charge counting would require a different gauge."]
out.extend(["", "U8 derives the switched 3.3 V I/O supply for J5 pin 24 from V_LTE. J5 pins 2, 39, 41 and 52 carry the 3.79 V main supply. Both rails follow the modem enable."])


out.extend(["", "## DM9051NP 与 SPI3", "",
"在 ESP-IDF 6.x 添加 espressif/dm9051 组件，用 DM9051_DEFAULT_CONFIG(SPI3_HOST, &spi_devcfg) 创建配置，再调用 esp_eth_mac_new_dm9051() 和 esp_eth_phy_new_dm9051()。SPI mode 0，IO41 作片选，int_gpio_num=48。显示使用 SPI2_HOST，两路分别申请 SPI_DMA_CH_AUTO。先以 10 MHz 联通，再以 20 MHz 验证长包和显示并发。更高频率需要示波器和误包率测试。", "",
"U9.12 EECK 经 R52 拉到 ETH_3V3，POR 时 INT 低有效。WOL 内部下拉选择推挽输出，EECS 内部下拉关闭 BIST。U9.9 TEST3 接高，U9.22 TEST2 接地。上游 MAC 驱动初始化写 INTCR(0x39)=0x00，运行时 IO48 高有效，使用上升沿。热复位前先停 MAC，复位后重新初始化。", "",
"U7.2 ROW6 作 GPIO 输出。KP_GPIO1=0x3F 保留六行扫描。先将 GPIO_DAT_OUT1 位 6 预置为 0，再设置 GPIO_DIR1 位 6 为输出，低电平保持至少 2 ms 后拉高；读改写应保留其他位。待 RC 和晶振稳定，延迟 20 ms 再访问 SPI。phy_config.reset_gpio_num=-1，先由板级 I²C 程序完成复位。R46 为 10 kΩ，C50 为 100 nF，C51 并联 1 µF。手册指定 RSTB 低脉宽至少 1 ms。", "",
"| U9 脚号 | Davicom 信号 | Rev B 电网 |", "|---:|---|---|"])
eth=next(p for p in parts if p.ref=="U9")
for n in range(1,34):
    out.append(f"| {n} | {eth.names[str(n)]} | {eth.pins[str(n)] or 'NC'} |")
out.extend(["", "J9 的 1/2 是 TD+/TD−，3/6 是 RD+/RD−，4、5 分别接 AV18_TX、AV18_RX。J9.8 与两只 SH 固定脚同接 CHASSIS。绿灯由 ETH_LINK 灌电流，黄灯由 ETH_SPEED 灌电流，阳极分别经 510 Ω 接 ETH_3V3。芯片 LED 模式寄存器决定 Link/Activity 显示。", "",
"[Davicom 手册，§5、§6.30、§11.4、§12](https://www.davicom.com.tw/pddocs/DM9051%28I%29-12-MCO-DS-P01_03302015.pdf) · [Espressif MAC 实现](https://github.com/espressif/esp-eth-drivers/blob/master/dm9051/src/esp_eth_mac_dm9051.c) · [IDF 组件与构造器](https://components.espressif.com/components/espressif/dm9051)"])
doc.write_text("\n".join(out)+"\n",encoding="utf8")
