# Lights Out — Custom 5×5 RP2040 PCB

**A physical implementation of the Lights Out puzzle, designed in KiCad and controlled by a Raspberry Pi Pico.**

!\[Completed 5×5 Lights Out prototype](media/board-front.jpg)

!\[Video](media/board\_video.mp4)

**Project status:** Functional prototype.

## Overview

I designed and assembled a custom two-layer printed circuit board with 25 mechanical game switches and 25 individually addressable RGB LEDs. An RP2040-based Raspberry Pi Pico runs the game logic. An MCP23017 I²C GPIO expander reads the 5×5 switch matrix, while the Pico drives a serpentine chain of SK6812MINI-E LEDs through a 5 V logic-level buffer.

The project covers schematic capture, PCB layout, component sourcing, outsourced PCB assembly, through-hole soldering, embedded firmware, and hardware troubleshooting.

## Demonstrated features

* Playable 5×5 **Lights Out**: pressing a switch toggles its light and the orthogonally adjacent lights.
* 25 addressable RGB LEDs with adjustable software color and brightness.
* 5×5 switch scanning via an **MCP23017** over I²C.
* A 5 V LED-data level shifter between the 3.3 V RP2040 output and the LED chain.
* MicroPython firmware stored on the Pico as `main.py` so the program launches at startup.

**Validation note:** The LED chain has illuminated during testing, but intermittent wiring at the external power connector is still being corrected. Do not interpret the list above as a claim that all 25 switches and LEDs have passed a complete acceptance test.

## Hardware

|Item|Implementation|
|-|-|
|Controller|Raspberry Pi Pico (RP2040)|
|Custom board|Two-layer PCB designed in KiCad|
|Game switches|25 mechanical switches in a 5×5 matrix|
|Extra controls|5 additional mechanical switches (firmware integration in progress)|
|Switch interface|MCP23017 I²C GPIO expander|
|Addressable lighting|25 SK6812MINI-E RGB LEDs, serpentine daisy chain|
|Logic-level conversion|SN74AHCT1G125 buffer + 330 Ω series resistor|
|LED power|External regulated 5 V supply connected at J1|
|Pico power/programming|Micro-USB|
|Display|Optional I²C OLED|

**Pin summary:** Pico GP0 = I²C SDA, GP1 = I²C SCL, GP2 = LED data. The five separate control switches are wired to GP11–GP15 (their individual functions are not finalized). See [Hardware Documentation](docs/hardware.md).

## How the game works

Each of the 25 cells has an on/off state. Pressing a game switch flips the state of that cell and its immediate up/down/left/right neighbors. The objective is to turn off every light.

Puzzles are generated from a blank grid by applying valid moves, which guarantees that each generated puzzle has at least one solution.

## Firmware

* **Language:** MicroPython
* **Libraries:** `machine`, `neopixel`, `time`, `random`
* **Development environment:** Thonny
* **Startup:** Save the working game program as `main.py` on the Pico

> Saving `main.py` makes the program persistent. Saving an unfinished puzzle across power cycles is a planned feature, not implemented in the current example.

## Engineering work

* Designed and routed the PCB in **KiCad**, including an LED data chain and a switch matrix.
* Integrated the **MCP23017** to reduce the number of Pico GPIO pins required.
* Assembled through-hole switches and Pico headers on the manufactured PCB.
* Used MicroPython for game logic and hardware testing, including mapping the serpentine LED chain.
* Debugged intermittent external 5 V wiring using a multimeter and standalone LED test scripts.

## Next steps

* Expand the matrix to 10x10 or 15x15
* Implement usb C functionality
* Implement other game modes

