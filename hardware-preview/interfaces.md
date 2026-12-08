# Board interfaces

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
