# CoTerm-1 Rev B — SPI3 有线以太网评估板

[打开 KiCad 工程](kicad/CoTerm-1_RevB.kicad_pro) · [13 页原理图](exports/schematic.pdf) · [四层 PCB](kicad/CoTerm-1_RevB.kicad_pcb) · [BOM 与逐料差额](BOM.csv) · [引脚与时序](interfaces.md) · [验证记录](verification.md)

Rev B 保留 Rev A 的 **122 × 143 × 1.60 mm** 板框、55 键键盘、18650 电池座和 USB 模式 Mini Card。屏幕使用 SPI2，新增的 Davicom **DM9051NP** 独占 SPI3。按键扩展器 U7 接管以太网复位，IO47 可供后续评估。PCB、原理图、封装表和装配模型均可在本目录打开。

## 变更对照

| 功能 | Rev A | Rev B |
|---|---|---|
| USB-C CC1/CC2 | 两个 Rd，同时接 IO1/IO2 ADC | 保留 R20/R21 的 5.1 kΩ 和 CC 保护器件，移除 MCU 支线。Rev A 网表没有单独的两颗 ADC 串联电阻 |
| 充电控制 | IO4 驱动 Q6，默认硬件禁止充电 | 删除 Q6、R6、R7，U2 的低有效 CE 接地，通过 CHG_CONFIG 和 watchdog 管理充电 |
| LCD/触摸 | 独立触摸复位、备用 J8 | J7.4 与 J7.11 共用 IO13，触摸中断仍用 IO42，删除 J8 |
| WWAN | Q8 控制禁用输入，Q9 读状态 | 删除 Q8/Q9 及 R40/R41/R42。R43 从 U8 的开关域 3.3 V 上拉 J5.20。IO21 硬关电，USB AT 负责优雅关机 |
| Ethernet | 无 | U9、Y1、J9、偏置、保护及复位网络；五根 ESP32-S3 原生信号，U7 ROW6 执行硬复位 |

CPU 为 ESP32-S3-WROOM-1-N16R8。SPI2 接 4 英寸 ST7796S 显示，TCA8418 的 ROW0–5、COL0–9 和每键 BAT54WS 保持原配，麦克风为 Knowles I²S。侧边的 TF、USB-C、PTT 和电源拨动开关沿用 Rev A。FSUSB42 切换原生 USB，J2 提供独立 UART0。BQ25895/TPS63060 保留无电池 USB 启动路径。电池座为 Keystone 1042，沿用极性检测、MOSFET、DW01 和 NTC。LTC3119 供 J5 主电源约 3.79 V，U8 专供 pin 24 的 3.3 V。

CE 固定有效后，插入电源至固件接管之间以及 watchdog 超时后都有可能按芯片默认参数充电。R8 和 IINDPM/VINDPM 是输入限流、输入电压调节手段。CC 采样移除后无法从 Rp 判别 1.5 A 或 3 A 广播。未知电源应保守限流；有线链路、LCD 和 4G 同时工作时，按已知适配器、线缆和电池补流能力分配功率。上电、USB 限流和安全充电需在样机验证。[TI BQ25895](https://www.ti.com/product/BQ25895)

## Ethernet

U9 采用 5 × 5 mm、0.5 mm 引脚间距、标称 3.50 × 3.50 mm exposed pad 的 QFN-32，底焊盘 33 接 GND。BGRES 为第 1 脚，经 R44 的 6.8 kΩ、1% 回到与第 5 脚相同的地。FB1 将 3V3 滤成 ETH_3V3，供 15、21、29 脚；各处布置 100 nF，并配置 10 µF 储能。内部 1.8 V 的接收、发送输出分别在 2 和 8 脚，每支配 100 nF、47 µF、两颗 49.9 Ω 1% 终端和对应的网变中心抽头。四只 PESD5V0U1UL 在 PHY 一侧保护数据线。Y1 为 25 MHz、CL=12 pF，X1/X2 各配 18 pF；按每端对称估算，串联等效 9 pF 加约 3 pF 寄生，样机需复核频偏及起振。[Davicom 数据手册，第 8–11、55、57 页](https://www.davicom.com.tw/pddocs/DM9051%28I%29-12-MCO-DS-P01_03302015.pdf) · [Davicom 评估板电路 V2.1](https://dtsheet.com/doc/1251782/circuit---davicom-semiconductor-inc.)

SPI3 使用 IO1/2/4/41/48，分别为 SCLK/MOSI/MISO/CS/INT。上电硬件 strap 选择低有效 INT。上游 Espressif MAC 初始化会改写为**高有效**，按上升沿服务 IO48。软件可直接使用 espressif/dm9051 提供的 MAC/PHY 构造器。上层继续使用 esp_eth、esp_netif 和 lwIP。若后续 A/B 对比 W5500，可复用这个软件分层和 SPI 信号定义，但两个控制器的封装、偏置、寄存器和驱动实例不同。[Espressif DM9051 组件](https://components.espressif.com/components/espressif/dm9051) · [中断配置源码](https://github.com/espressif/esp-eth-drivers/blob/master/dm9051/src/esp_eth_mac_dm9051.c)

## RJ45、隔离与整机装配

J9 为 HanRun HR911105A A/6 卧式带磁 MagJack，安装在背面，从正视图的左上侧边插线。1 脚中心在 **(16.80, 34.45) mm**，相对左上板角；开口朝 −X。A/6 图纸的壳体为 **21.20 × 16.00 × 13.30 mm**，通用公差 ±0.25 mm。按板内 F.Fab 壳体轮廓，边口略伸出板边。插头、锁扣、网线护套所需空间在左侧壳体开窗外。图纸和库封装的壳体尺寸有约 0.1 mm 差异，打样前用到货样品核对孔位、开口和插拔力。[HanRun A/6 机械图，第 2–3 页](https://hrdzcn.oss-cn-beijing.aliyuncs.com/202601/26c2884b07a6bfa.pdf)

壳体 SH 与 J9.8 接独立 CHASSIS。C55 为 1 nF、2 kV，R55 为 1 MΩ 高压型，两者并联接系统地。连接器自带网变和线缆端共模终端。四个铜层均有禁止铺铜的区域，网变主体下另设四层禁走线、禁过孔区。2 kV 是 C55 的额定值；成板绝缘耐压、爬电距离和 ESD 需按整机试验条件验收。1 MΩ 提供直流泄放，屏蔽壳到系统地不应按开路绝缘件验收。

| Z 向截面 | Rev A | Rev B |
|---|---:|---:|
| 电池与电池座背面预留 | 19.60 mm | 19.60 mm |
| J9 壳体背面高度 | — | 13.30 mm 标称，13.55 mm 公差上限 |
| 后盖/取出间隙 + 主板 + 目标薄屏组件 + 前唇 | 1.45 + 1.60 + 3.85 + 0.45 mm | 同 Rev A |
| 电池截面整机目标 | 26.95 mm | 26.95 mm |
| STEP 中的显示包络替代薄屏目标时 | 约 29.1 mm | 约 29.1 mm |

J9 与电池在板面错开。即使按 J9 壳体公差上限，背面仍比电池预留浅 6.05 mm。前侧装配同样需要核对：J9 穿板焊尾、屏蔽固定脚和塑胶定位柱在屏模组下方。装配图采用 0.65 mm 起始净空；该区域需采用限高剪脚/整脚工艺，正面焊点和定位柱突出量目标 ≤0.40 mm，并用绝缘片及实物塞规核对。所选薄屏实际背板、粘接公差、排线弯折与电池门决定整机最终厚度。Rev B 显示参考包络按板正视图向下移动 6 mm，键位及电池座坐标保持 Rev A。

## 单机材料成本

| 采购批量 | Rev A 基础材料 | Rev B 基础材料 | 新增 34 个装配位 | 删除 9 个装配位 | 净增加 |
|---:|---:|---:|---:|---:|---:|
| 100 | $96.2490 | $101.4120 | $5.8620 | −$0.6990 | **$5.1630** |
| 500 | $80.6792 | $85.2745 | $5.2173 | −$0.6220 | **$4.5953** |
| 1000 | $72.4641 | $76.6978 | $4.8069 | −$0.5732 | **$4.2337** |

沿用 Rev A 的美元预算单价、数量折扣和基础套件口径，属于询价前估算。BOM 逐料列出 Rev A 位号、本版增删位号、各批量单价和差额。PCB、面板、外壳与键帽的预算保持同口径。实际开窗、整脚工时、射频/EMC 测试、返修和量产良率需单独报价。用户自备电芯、无线卡、SIM 和天线。

## 文件与许可

- [原理图 PDF](exports/schematic.pdf)、[逐页 SVG](exports/sheets)、[键盘图](exports/keyboard.svg)
- [正面图](exports/pcb_front.png)、[背面图](exports/pcb_back.png)、[正面铜层](exports/pcb_front.svg)、[背面铜层](exports/pcb_back.svg)
- [Gerber、钻孔及 IPC-D-356](exports/gerber_preview)、[放置坐标](exports/placement.csv)、[装配 STEP](exports/CoTerm-1_RevB_PCB_3D.step)
- [ERC](exports/erc.rpt)、[DRC 与网表一致性](exports/drc.rpt)、[尺寸统计](exports/board_stats.txt)
- 原创设计与工程数据使用 [CERN-OHL-S-2.0](LICENSE.txt)。KiCad 系统库使用其上游许可和设计文件例外。项目本地装配包络用于结构评估。
