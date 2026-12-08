# Pinout and Signal Mapping — 5×5 Lights Out PCB

**Controller:** Raspberry Pi Pico (RP2040)  
1. Connection overview

|Function|Pico GPIO / supply|Pico physical pin|PCB connection|Status in reference design|
|-|-|-:|-|-|
|I²C data|GP0 / I2C0 SDA|**1**|MCP23017 U1, pin 13 (`SDA`); pull-up R1|Connected|
|I²C clock|GP1 / I2C0 SCL|**2**|MCP23017 U1, pin 12 (`SCL`); pull-up R2|Connected|
|Ground|GND|**3**|Shared board GND|Connected|
|LED data output|GP2|**4**|U2 pin 2 (`A`), then U2 output → R3 → D26 data input|Connected|
|Additional Pico ground pins|GND|**8, 13, 18, 23, 28, 38**|Shared board GND|Connected|
|3.3 V output|3V3(OUT)|**36**|MCP23017 supply, reset pull-high and I²C pull-ups|Connected|
|Navigation inputs|GP11–GP15|**15, 16, 17, 19, 20**|Routed Directly to pins 15-20 on the Pico|Connected|

**Pico orientation:** With the Pico's component side facing you and USB connector at the top, physical **pin 1** is top-left and **pin 40** is top-right. When looking at solder joints on the underside of the main PCB, left/right appear mirrored.

Only the active signals and relevant power pins are listed above; other Pico GPIOs are unused in the saved PCB routing.

## 2\. MCP23017 I²C GPIO expander (U1)

|U1 physical pin|Signal|Connected to|Function|
|-:|-|-|-|
|**9**|VDD|`3V3`|3.3 V chip supply|
|**10**|VSS|`GND`|Ground|
|**12**|SCL|Pico GP1, R2|I²C clock|
|**13**|SDA|Pico GP0, R1|I²C data|
|**15, 16, 17**|A0, A1, A2|GND|I²C address selection = `0x20`|
|**18**|RESET|3V3|Normal operation (held high)|
|**1–5**|GPB0–GPB4|`ROW4` through `ROW0`|Matrix row inputs|
|**22–26**|GPA1–GPA5|`COL4` through `COL0`|Matrix column drivers|

I²C pull-ups **R1 and R2 are each 4.7 kΩ to 3.3 V**. The working MicroPython firmware communicates with the MCP23017 at **7-bit address `0x20`**.

### Switch matrix — exact PCB net mapping

In the saved KiCad design, **SW1 is `ROW0/COL0`** and **SW25 is `ROW4/COL4`**.

|Logical row / switches|U1 port bit|U1 physical pin|KiCad net|
|-|-|-:|-|
|Row 1 — SW1–SW5|**GPB4** (bit 4)|**5**|`ROW0`|
|Row 2 — SW6–SW10|**GPB3** (bit 3)|**4**|`ROW1`|
|Row 3 — SW11–SW15|**GPB2** (bit 2)|**3**|`ROW2`|
|Row 4 — SW16–SW20|**GPB1** (bit 1)|**2**|`ROW3`|
|Row 5 — SW21–SW25|**GPB0** (bit 0)|**1**|`ROW4`|

|Logical column / switches|U1 port bit|U1 physical pin|KiCad net|
|-|-|-:|-|
|Column 1 — SW1, SW6, SW11, SW16, SW21|**GPA5** (bit 5)|**26**|`COL0`|
|Column 2 — SW2, SW7, SW12, SW17, SW22|**GPA4** (bit 4)|**25**|`COL1`|
|Column 3 — SW3, SW8, SW13, SW18, SW23|**GPA3** (bit 3)|**24**|`COL2`|
|Column 4 — SW4, SW9, SW14, SW19, SW24|**GPA2** (bit 2)|**23**|`COL3`|
|Column 5 — SW5, SW10, SW15, SW20, SW25|**GPA1** (bit 1)|**22**|`COL4`|

## 3\. RGB LED data signal

The 25 LEDs are **SK6812MINI-E**, reference designators **D26–D50**.

|Component|Pin / connection|PCB net or function|
|-|-|-|
|U2 (SN74AHCT1G125)|Pin **1**, `/OE`|GND — enables buffer|
|U2|Pin **2**, `A`|Pico GP2|
|U2|Pin **3**, GND|Ground|
|U2|Pin **4**, `Y`|Output toward R3|
|U2|Pin **5**, VCC|External 5 V rail|
|R3|330 Ω|Series resistor before first LED data input|
|D26|DIN|First LED in data chain|
|D50|DOUT|Unconnected (end of chain)|



### LED pixel order and physical positions

The LEDs are routed in a serpentine path. The MicroPython `NeoPixel` index is **0-based**.

|Physical matrix row (left → right in KiCad top view)|LED references|NeoPixel indices|
|-|-|-|
|Row 1|D26, D27, D28, D29, D30|0, 1, 2, 3, 4|
|Row 2|D35, D34, D33, D32, D31|9, 8, 7, 6, 5|
|Row 3|D36, D37, D38, D39, D40|10, 11, 12, 13, 14|
|Row 4|D45, D44, D43, D42, D41|19, 18, 17, 16, 15|
|Row 5|D46, D47, D48, D49, D50|20, 21, 22, 23, 24|

## 4\. Power distribution

|Source / component|Pin or terminal|Connection|
|-|-|-|
|**J1** screw terminal|**1**|Regulated external `+5V` input|
|**J1** screw terminal|**2**|`GND` input|
|**Pico**|USB Micro-B|Pico's normal programming/power input|
|**Pico**|Physical pin **36**|`3V3(OUT)`, powers MCP23017 and I²C pull-ups|
|**U2**|Pin **5**|`+5V` from J1|
|**D26–D50**|VDD nets|`+5V` from J1|
|**C26**, 470 µF|Pad **1 (+)**|`+5V`|
|**C26**, 470 µF|Pad **2 (−)**|`GND`|

## 5\. Optional OLED interface

A four-pin I²C OLED may share the MCP23017's I²C bus. The previously discussed OLED has pins labeled **GND, VCC, SCL, SDA**, top-to-bottom.

|OLED label|Pico connection|Pico physical pin|
|-|-|-:|
|GND|GND|3|
|VCC|3V3(OUT), **only if OLED module supports 3.3 V**|36|
|SCL|GP1 / I²C SCL|2|
|SDA|GP0 / I²C SDA|1|

## 6\. Auxiliary control switches — design revision needs confirmation

An earlier design plan assigned five additional controls as follows:

|Proposed switch|Intended action|Proposed Pico GPIO|Pico physical pin|
|-|-|-|-:|
|SW26|North|GP12|16|
|SW27|West|GP11|15|
|SW28|Center|GP13|17|
|SW29|East|GP15|20|
|SW30|South|GP14|19|



