
from machine import Pin, I2C
from neopixel import NeoPixel
from time import sleep_ms
from random import randint

# ==========================================
# 1. CONFIGURATION
# ==========================================

SIZE = 5
NUM_LEDS = 25
LED_PIN = 2
ADDR = 0x20

WHITE = (255, 255, 255  )  # Much brighter purple
OFF = (0, 0, 0)

# ==========================================
# 2. SET UP RGB LEDS
# ==========================================

leds = NeoPixel(Pin(LED_PIN, Pin.OUT), NUM_LEDS)

leds.fill(OFF)
leds.write()

# ==========================================
# 3. SET UP MCP23017
# ==========================================

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=100000)

IODIRA = 0x00
IODIRB = 0x01
GPPUB = 0x0D
GPIOB = 0x13
OLATA = 0x14

def write_reg(reg, value):
    i2c.writeto_mem(ADDR, reg, bytes([value]))

def read_reg(reg):
    return i2c.readfrom_mem(ADDR, reg, 1)[0]

if ADDR not in i2c.scan():
    raise OSError("MCP23017 not found at 0x20")

# Corrected switch mapping
ROW_BITS = [0, 1, 2, 3, 4]
COL_BITS = [1, 2, 3, 4, 5]

write_reg(IODIRA, 0xFF)
write_reg(IODIRB, 0xFF)
write_reg(GPPUB, 0x1F)
write_reg(OLATA, 0x00)

# ==========================================
# 4. SWITCH SCANNING
# ==========================================

def scan_buttons():
    pressed = set()

    for col in range(5):
        bit = COL_BITS[col]

        # Activate one column
        write_reg(IODIRA, 0xFF & ~(1 << bit))
        sleep_ms(2)

        values = read_reg(GPIOB)

        for row in range(5):
            row_bit = ROW_BITS[row]

            if not (values & (1 << row_bit)):
                switch_number = row * 5 + col + 1
                pressed.add(switch_number)

        # Deactivate column
        write_reg(IODIRA, 0xFF)

    return pressed

# ==========================================
# 5. LED POSITION MAPPING
# ==========================================

# LEDs are connected in a snake pattern.
# Every second row goes backward.

def get_led_index(row, col):
    if row % 2 == 1:
        col = 4 - col

    return row * 5 + col

# ==========================================
# 6. LIGHTS OUT GAME LOGIC
# ==========================================

# 0 = OFF
# 1 = ON
board = [[0 for _ in range(5)] for _ in range(5)]

def toggle_cell(row, col):
    if 0 <= row < 5 and 0 <= col < 5:
        board[row][col] ^= 1

def make_move(row, col):
    # Toggle selected light and neighbors
    toggle_cell(row, col)
    toggle_cell(row - 1, col)
    toggle_cell(row + 1, col)
    toggle_cell(row, col - 1)
    toggle_cell(row, col + 1)

def update_leds():
    for row in range(5):
        for col in range(5):
            index = get_led_index(row, col)

            if board[row][col] == 1:
                leds[index] = WHITE
            else:
                leds[index] = OFF

    leds.write()

def is_solved():
    for row in board:
        for cell in row:
            if cell == 1:
                return False

    return True

# ==========================================
# 7. GENERATE A RANDOM SOLVABLE GAME
# ==========================================

def new_game():
    global board

    # Start with all lights OFF
    board = [[0 for _ in range(5)] for _ in range(5)]

    # Apply random valid moves.
    # This guarantees the puzzle is solvable.
    while True:
        board = [[0 for _ in range(5)] for _ in range(5)]

        for i in range(12):
            row = randint(0, 4)
            col = randint(0, 4)

            make_move(row, col)

        if not is_solved():
            break

    update_leds()

    print()
    print("=======================")
    print("NEW LIGHTS OUT GAME")
    print("=======================")
    print("Turn off all 25 lights!")

# ==========================================
# 8. MAIN PROGRAM
# ==========================================

print("MCP23017 connected!")
print("Starting Lights Out...")

new_game()

last_pressed = set()
moves = 0

try:
    while True:
        current = scan_buttons()

        # Only register NEW button presses
        for number in sorted(current - last_pressed):

            row = (number - 1) // 5
            col = (number - 1) % 5

            make_move(row, col)
            update_leds()

            moves += 1

            print(
                "SW{} pressed | Move {}".format(
                    number, moves
                )
            )

            # Check for victory
            if is_solved():
                print()
                print("YOU WIN!")
                print("Moves:", moves)

                sleep_ms(2000)

                moves = 0
                new_game()

                break

        last_pressed = current

        sleep_ms(40)

except KeyboardInterrupt:
    print("Game stopped.")

finally:
    leds.fill(OFF)
    leds.write()

    write_reg(IODIRA, 0xFF)
