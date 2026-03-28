from machine import Pin, PWM
import time

# =========================
# کلاس موتور PWM
# =========================
class MotorPWM:
    def __init__(self, en_pin, in1_pin, in2_pin, freq=1000):
        self.in1 = Pin(in1_pin, Pin.OUT)
        self.in2 = Pin(in2_pin, Pin.OUT)

        self.en = PWM(Pin(en_pin))
        self.en.freq(freq)
        self.en.duty_u16(0)

    def forward(self, speed):
        self.in1.value(1)
        self.in2.value(0)
        self.en.duty_u16(speed)

    def stop(self):
        self.en.duty_u16(0)
        self.in1.value(0)
        self.in2.value(0)

# =========================
# موتور‌ها
# =========================
left_motor = MotorPWM(13, 12, 5)
right_motor = MotorPWM(15, 14, 11)

print("PWM motor test starting...")

try:
    # ---------- افزایش سرعت ----------
    for speed in range(8000, 35000, 3000):
        print("Speed:", speed)
        left_motor.forward(speed)
        right_motor.forward(speed)
        time.sleep(1.2)

    # ---------- نگه‌داشتن ----------
    print("Hold speed")
    time.sleep(2)

    # ---------- کاهش سرعت ----------
    for speed in range(35000, 8000, -3000):
        print("Speed:", speed)
        left_motor.forward(speed)
        right_motor.forward(speed)
        time.sleep(1.2)

finally:
    left_motor.stop()
    right_motor.stop()
    print("Test finished")
