from machine import Pin
from utime import sleep

pin = Pin("LED", Pin.OUT)


print("LED starts flashing...")
while True:
    try:
        pwm = Pin(10, Pin.OUT)
        pwm.on()
        print(pwm.value())
        pwm.off()
        print(pwm.value())
        
        Temp = Pin(28, Pin.IN)
        print(f'Temp:{Temp.value()}')
        pin.toggle()
        sleep(1) # sleep 1sec
    except KeyboardInterrupt:
        break
pin.off()
print("Finished.")
