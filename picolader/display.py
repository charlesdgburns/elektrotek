from machine import Pin, I2C
from utime import sleep_ms
import ssd1306

DISPLAY_SDA_PIN = 4
DISPLAY_SCK_PIN = 5


display = None

def initialize():
    global display
    try:
        i2c = I2C(0, scl=Pin(DISPLAY_SCK_PIN), sda=Pin(DISPLAY_SDA_PIN))
        devices = i2c.scan()
        if devices == [0x3C]:
            display_address = 0x3C
        elif devices == [0x3D]:
            display_address = 0x3D
        else:
            raise OSError(
                "Expected OLED at 0x3C or 0x3D; found {}".format(devices)
            )
        display = ssd1306.SSD1306_I2C(
            128,
            64,
            i2c,
            addr=display_address,
        )
    except OSError as error:
        raise OSError(
            "Display connection failed. Check SDA pin GP4, "
            "SCL pin GP5, power, and ground. Original error: {}".format(error)
        )

def tests(status, msg):
    '''Funktion til display af test beskeder'''
    display.fill(0)
    display.text(f"{status}", 0, 0)
    display.text(f"{msg}", 0, 30)
    display.show()
    sleep_ms(500)

def update(status, Temp=26.3, Vbat=6.9, Ibat=0.9, procent=83, Wh = 24, tid=23):
    """Args: 
    status: str()
    Temp: float()
    Vbat: float()
    Ibat: float()
    Procent: int()
    Tid: float()"""
    display.fill(0)
    display.text("{}".format(status), 0, 0)
    _draw_charge_bar(procent)
    display.text("{:.1f}m {:.1f}W {:.1f}Wh".format(tid/60, Vbat*Ibat, Wh), 0, 25)

    display.text("Temp  Vbat  Ibat", 0, 40)
    display.text("{:.0f}C   {:.1f}V  {:.1f}A".format(Temp, Vbat, Ibat), 0, 50)
    display.show()
    sleep_ms(500)
    
#vi har en subfunktion for at tegne opladningsprocentet op
def _draw_charge_bar(percent, x=0, y=12, width=128, height=8):
    percent = max(0, min(100, percent))
    display.rect(x, y, width, height, 1)
    fill_width = int((width - 4) * percent / 100)
    if fill_width > 0:
        display.fill_rect(x + 2, y + 2, fill_width, height - 4, 1)
