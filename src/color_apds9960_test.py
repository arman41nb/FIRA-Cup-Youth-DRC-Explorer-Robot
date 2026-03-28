from machine import I2C, Pin
from raw_apds9960 import RawAPDS9960
from color_apds9960 import ColorAPDS9960
import time

i2c = I2C(0, scl=Pin(17), sda=Pin(16))
raw_sensor = RawAPDS9960(i2c)
color_sensor = ColorAPDS9960(raw_sensor, "calibration.json")

while True:
    result = color_sensor.detect_color()
    if result:
        print("Detected color:", result['color_name'], "Raw data:", result['raw'])
    else:
        print("No calibration found!")
    time.sleep(0.1)
