from machine import Pin
import time

trig = Pin(18, Pin.OUT)
echo = Pin(19, Pin.IN)

def distance_cm():
    trig.low()
    time.sleep_us(2)

    trig.high()
    time.sleep_us(10)
    trig.low()

    while echo.value() == 0:
        pass
    start = time.ticks_us()

    while echo.value() == 1:
        pass
    end = time.ticks_us()

    duration = time.ticks_diff(end, start)
    distance = (duration * 0.0343) / 2
    return distance

while True:
    d = distance_cm()
    print("Distance:", d, "cm")
    time.sleep(0.5)
