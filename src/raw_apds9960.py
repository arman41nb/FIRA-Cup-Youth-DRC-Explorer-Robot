from machine import I2C, Pin
import time

class RawAPDS9960:
    APDS9960_I2C_ADDR = 0x39
    ENABLE = 0x80
    CDATAL = 0x94
    CDATAH = 0x95
    RDATAL = 0x96
    RDATAH = 0x97
    GDATAL = 0x98
    GDATAH = 0x99
    BDATAL = 0x9A
    BDATAH = 0x9B
    PON = 0b00000001
    AEN = 0b00000010

    def __init__(self, i2c: I2C, addr=APDS9960_I2C_ADDR):
        self.i2c = i2c
        self.addr = addr
        self._init_sensor()

    def _read_byte(self, reg):
        return self.i2c.readfrom_mem(self.addr, reg, 1)[0]

    def _write_byte(self, reg, value):
        self.i2c.writeto_mem(self.addr, reg, bytes([value]))

    def _read_word(self, reg):
        data = self.i2c.readfrom_mem(self.addr, reg, 2)
        return data[1] << 8 | data[0]

    def _init_sensor(self):
        self._write_byte(self.ENABLE, self.PON | self.AEN)

    def read_color(self):
        r = self._read_word(self.RDATAL)
        g = self._read_word(self.GDATAL)
        b = self._read_word(self.BDATAL)
        c = self._read_word(self.CDATAL)
        return {'red': r, 'green': g, 'blue': b, 'clear': c}
