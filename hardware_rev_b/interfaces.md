# Board interfaces

## ESP32-S3-WROOM-1-N16R8

| Module pad | Espressif signal | Rev B net | Hardware / firmware contract |
|---:|---|---|---|
| 1 | GND | GND | Ground including exposed pad 41. |
| 2 | 3V3 | 3V3 | U3 system rail. |
| 3 | EN | EN | 10 kΩ pull-up and 1 µF POR; RESET pulls low. |
| 4 | IO4 | ETH_MISO | SPI3 MISO, host input. |
| 5 | IO5 | PTT_N | Physical press pulls low through 1 kΩ; 10 kΩ / 100 nF release filter. |
| 6 | IO6 | KEY_IRQ | Active-low open drain; drain TCA8418 FIFO until empty. |
| 7 | IO7 | SCL | Shared I²C clock. 2.2 kΩ pull-up. |
| 8 | IO15 | SD_CLK | SDMMC slot, 1-bit mode. |
| 9 | IO16 | SD_CMD | SDMMC slot, 1-bit mode. |
| 10 | IO17 | SD_D0 | SDMMC slot, 1-bit mode. |
| 11 | IO18 | NC | Free native GPIO. |
| 12 | IO8 | SDA | Shared I²C data. 2.2 kΩ pull-up. |
| 13 | USB_D- | USB_N | GPIO19, native USB host D− directly to J5.36. |
| 14 | USB_D+ | USB_P | GPIO20, native USB host D+ directly to J5.38. |
| 15 | IO3 | NC | Strapping pin, left at module default. |
| 16 | IO46 | NC | Strapping pin, left at module default. |
| 17 | IO9 | LCD_CS | SPI panel, 3.3 V logic. |
| 18 | IO10 | LCD_DC | SPI panel, 3.3 V logic. |
| 19 | IO11 | LCD_MOSI | SPI panel, 3.3 V logic. |
| 20 | IO12 | LCD_CLK | SPI panel, 3.3 V logic. |
| 21 | IO13 | LCD_RST | Common active-low reset for the LCD and J7 touch controller. |
| 22 | IO14 | BL_PWM | Common-source MOSFET pulls LED control low; LOW = illumination on. Invert PWM duty. |
| 23 | IO21 | LTE_EN | Pulled low. Enable the buck-boost after source-budget check. |
| 24 | IO47 | NC | Free native GPIO. |
| 25 | IO48 | ETH_INT | DM9051NP pin 24. Rising-edge interrupt after MAC initialization. |
| 26 | IO45 | NC | Strapping pin, left at module default. |
| 27 | IO0 | BOOT_N | GPIO0 strap. Hold BOOT while tapping RESET for USB download. |
| 28 | IO35 | NC | Module PSRAM reservation. |
| 29 | IO36 | NC | Module PSRAM reservation. |
| 30 | IO37 | NC | Module PSRAM reservation. |
| 31 | IO38 | MIC_CLK | I²S standard, mono left slot. |
| 32 | IO39 | MIC_WS | I²S standard, mono left slot. |
| 33 | IO40 | MIC_DATA | I²S standard, mono left slot. |
| 34 | IO41 | ETH_CS | SPI3 chip select, active low. |
| 35 | IO42 | TP_IRQ | Optional capacitive touch. |
| 36 | RXD0 | UART_RX | UART0 RX; connect debugger TX, common GND. |
| 37 | TXD0 | UART_TX | UART0 TX; connect debugger RX, 3.3 V levels. |
| 38 | IO2 | ETH_MOSI | SPI3 MOSI, host output. |
| 39 | IO1 | ETH_SCLK | SPI3 SCLK, host output. |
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

Ctrl + A…Z emits 0x01…0x1A. Alt prefixes ESC. Shift uppercases ASCII letters. Fn and modifiers are held state. PTT uses its independent GPIO.

### Dome contact and membrane fabrication

SW1–SW55 are PCB features on F.Cu, with mask openings only and zero F.Paste. Pad 1 is a 4.4 mm OD / 3.2 mm ID split annulus connected to the scan row. Orient each 5.0 mm four-leg dome so that all legs land on the annulus away from the lower relief gap. Pad 2 is the 1.5 mm center contact, with a dedicated K net to the matching rear BAT54WS diode. Keep the front keyboard zone at y = 89–138 mm free of components, protruding metal, ink and solder. Tent ordinary vias outside the exposed contacts. Fill, cap and planarize any via in a dome contact before ENIG. Qualify 180–200 gf and one million cycles with the selected dome, finish and adhesive.

The 0.35 mm adhesive dome array sits under a 0.85 mm PET web with up to 0.15 mm emboss. The peak stack is 1.35 mm above the PCB and the spacebar overlay is 18 mm wide. The 1.45 mm front-shell pocket leaves 0.10 mm over the embossed key peaks.

## USB-C UART and native USB host

J3 D+/D− go to U10 CP2102N via PORT_P/PORT_N and the local D62/D63 clamps. D64 protects VBUS. The charger uses VBUS for power. U10 VREGIN, VDD and VIO share switched system 3V3, with C56 (4.7 µF), C57 (100 nF) and a 1 kΩ RST pull-up. R60/R61 (22.1 kΩ / 47.5 kΩ) are the USB VBUS sense divider.

With SW60 OFF, J3 remains available for charging and U10 has no functional 3V3 supply or intended USB-to-system back-power path. The nominal bridge supply current is 0 µA. The divider alone draws roughly 72 µA from 5 V USB. Measure actual off-state leakage and 3V3 rail voltage on the prototype. With SW60 ON on battery and J3 unplugged, CP2102N USB suspend supply current is typically 195 µA (about 0.2 mA).

U10 TXD and RXD cross to UART0 RX and TX through R58/R59 (470 Ω). J2 carries 3.3 V UART logic on pin 1 TX, pin 2 RX and pin 3 GND. Use a single active transmitter into UART_RX. Put the external TX driver in high impedance while using USB UART, and keep external inputs undriven while SW60 is OFF.

Q10/Q11 implement Espressif DevKitC automatic download with C24 (1 µF) on EN. SW56 BOOT and SW57 RESET still provide manual entry. The host uses the stock esptool reset sequence with SW60 ON.

| USB_DTR pin level | USB_RTS pin level | EN | BOOT_N |
|---:|---:|---|---|
| 1 | 1 | released | released |
| 0 | 0 | released | released |
| 1 | 0 | low (Q10) | released |
| 0 | 1 | released | low (Q11) |

J5 is the sole endpoint of the ESP32-S3 native USB host path. U5.13/GPIO19 → J5.36 (D−), U5.14/GPIO20 → J5.38 (D+). Use the ESP32-S3 USB host stack with the supported modem USB composition. UART0 handles console and firmware download through J3. GPIO18 and GPIO47 are free.

[Silicon Labs CP2102N datasheet, Fig. 2.3, Fig. 2.6 and Table 3.2](https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf) · [Espressif ESP32-S3 boot mode selection](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html)

## Cable and expansion interfaces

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
| 11 | LCD_RST |
| 12 | SDA |
| 13 | TP_IRQ |
| 14 | 3V3 |

J7 is a 0.5 mm contact-pitch FFC interface. Confirm cable contact face and pin-1 continuity before mating the module. J7 pins 4 and 11 share LCD_RST. Reset the panel and touch IC together, then reinitialize both. The LCD carries its own unused SD socket; J7.14 holds its chip select high.

The user-facing microSD slot is J4. Pull-ups on CMD and DAT0–3 preserve SD power-up behavior in 1-bit mode. CLK has a shunt ESD clamp. Start at identification frequency and validate the fastest reliable SD clock on hardware.

J5 routes USB D−/D+ on 36/38. SIM VCC/IO/CLK/RST are on 8/10/12/14. J6 receives the card-generated 1.8/3 V SIM rail; keep MCU rails off the SIM contacts. R43 pulls W_DISABLE_N (pin 20) to the switched 3.3 V on pin 24. Pin 28 is unused. Send the radio-specific orderly shutdown AT command, observe the USB disconnect and required shutdown interval, then pull LTE_EN low. The 3.8 V slot is dedicated to qualified WWAN cards. Never insert an SSD, Wi-Fi card or general Mini PCIe card.

CE is tied low. CHG_CONFIG controls charging over I?C. Charging can begin with chip defaults before firmware runs or after watchdog reset. Read BQ25895 VBAT and SYS ADC registers for battery voltage and input/battery status. An estimate based on voltage under load is approximate; charge counting would require a different gauge.

U8 derives the switched 3.3 V I/O supply for J5 pin 24 from V_LTE. J5 pins 2, 39, 41 and 52 carry the 3.79 V main supply. Both rails follow the modem enable.

## DM9051NP 与 SPI3

在 ESP-IDF 6.x 添加 espressif/dm9051 组件，用 DM9051_DEFAULT_CONFIG(SPI3_HOST, &spi_devcfg) 创建配置，再调用 esp_eth_mac_new_dm9051() 和 esp_eth_phy_new_dm9051()。SPI mode 0，IO41 作片选，int_gpio_num=48。显示使用 SPI2_HOST，两路分别申请 SPI_DMA_CH_AUTO。先以 10 MHz 联通，再以 20 MHz 验证长包和显示并发。更高频率需要示波器和误包率测试。

U9.12 EECK 经 R52 拉到 ETH_3V3，POR 时 INT 低有效。WOL 内部下拉选择推挽输出，EECS 内部下拉关闭 BIST。U9.9 TEST3 接高，U9.22 TEST2 接地。上游 MAC 驱动初始化写 INTCR(0x39)=0x00，运行时 IO48 高有效，使用上升沿。热复位前先停 MAC，复位后重新初始化。

U7.2 ROW6 作 GPIO 输出。KP_GPIO1=0x3F 保留六行扫描。先将 GPIO_DAT_OUT1 位 6 预置为 0，再设置 GPIO_DIR1 位 6 为输出，低电平保持至少 2 ms 后拉高；读改写应保留其他位。待 RC 和晶振稳定，延迟 20 ms 再访问 SPI。phy_config.reset_gpio_num=-1，先由板级 I²C 程序完成复位。R46 为 10 kΩ，C50 为 100 nF，C51 并联 1 µF。手册指定 RSTB 低脉宽至少 1 ms。

| U9 脚号 | Davicom 信号 | Rev B 电网 |
|---:|---|---|
| 1 | BGRES | BGRES |
| 2 | AVDD_RX | AV18_RX |
| 3 | RX+ | RX_P |
| 4 | RX- | RX_N |
| 5 | AGND | GND |
| 6 | TX+ | TX_P |
| 7 | TX- | TX_N |
| 8 | AVDD_TX | AV18_TX |
| 9 | TEST3 | ETH_3V3 |
| 10 | GP1 | NC |
| 11 | EEDIO | NC |
| 12 | EECK | IRQ_STRAP |
| 13 | EECS | NC |
| 14 | WOL | NC |
| 15 | VDD33 | ETH_3V3 |
| 16 | FDXLED | NC |
| 17 | SPI_CSN | ETH_CS |
| 18 | SPI_CK | ETH_SCLK |
| 19 | SPI_MOSI | ETH_MOSI |
| 20 | SPI_MISO | ETH_MISO |
| 21 | VDD33 | ETH_3V3 |
| 22 | TEST2 | GND |
| 23 | GP2 | NC |
| 24 | INT | ETH_INT |
| 25 | LINKLED | ETH_LINK |
| 26 | SPDLED | ETH_SPEED |
| 27 | RSTB | ETH_RST |
| 28 | GP3 | NC |
| 29 | VDD33 | ETH_3V3 |
| 30 | X2 | ETH_XO |
| 31 | X1 | ETH_XI |
| 32 | AGND | GND |
| 33 | VSS | GND |

J9 的 1/2 是 TD+/TD−，3/6 是 RD+/RD−，4、5 分别接 AV18_TX、AV18_RX。J9.8 与两只 SH 固定脚同接 CHASSIS。绿灯由 ETH_LINK 灌电流，黄灯由 ETH_SPEED 灌电流，阳极分别经 510 Ω 接 ETH_3V3。芯片 LED 模式寄存器决定 Link/Activity 显示。

[Davicom 手册，§5、§6.30、§11.4、§12](https://www.davicom.com.tw/pddocs/DM9051%28I%29-12-MCO-DS-P01_03302015.pdf) · [Espressif MAC 实现](https://github.com/espressif/esp-eth-drivers/blob/master/dm9051/src/esp_eth_mac_dm9051.c) · [IDF 组件与构造器](https://components.espressif.com/components/espressif/dm9051)
