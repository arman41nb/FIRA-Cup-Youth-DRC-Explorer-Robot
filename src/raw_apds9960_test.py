from machine import *
from raw_apds9960 import RawAPDS9960
import time

i2c = I2C(0, scl=Pin(17), sda=Pin(16))
sensor = RawAPDS9960(i2c)

while True:
    raw = sensor.read_color()
    print(raw)
    time.sleep(0.5)
