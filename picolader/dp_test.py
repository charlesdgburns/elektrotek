from machine import Pin, I2C
import ssd1306


i2c = I2C(0, scl=Pin(5), sda=Pin(4), freq=400000)

display = ssd1306.SSD1306_I2C(
    128,
    64,
    i2c,
    addr=0x3C,
)

display.fill(0)
display.text("Pico charger", 0, 0)
display.text("Display works", 0, 16)
display.show()