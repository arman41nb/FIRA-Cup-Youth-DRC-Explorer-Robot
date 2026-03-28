from machine import Pin
import time

# ==============================
# L293D - گریپر
# ==============================
en1_b = Pin(8, Pin.OUT)
in1_b = Pin(9, Pin.OUT)
in2_b = Pin(10, Pin.OUT)

en2_b = Pin(7, Pin.OUT)
in3_b = Pin(6, Pin.OUT)
in4_b = Pin(2, Pin.OUT)

en1_b.value(1)
en2_b.value(1)

# ==============================
# تابع عمومی گریپر
# ==============================
def drive_gripper(m1_dir, m1_time, m2_dir, m2_time):
    """
    m*_dir :  1 = close , -1 = open , 0 = stop
    m*_time:  زمان حرکت هر موتور (ثانیه)
    """

    start = time.ticks_ms()

    # موتور 1
    if m1_dir == 1:
        in1_b.value(1); in2_b.value(0)
    elif m1_dir == -1:
        in1_b.value(0); in2_b.value(1)
    else:
        in1_b.value(0); in2_b.value(0)

    # موتور 2
    if m2_dir == 1:
        in3_b.value(1); in4_b.value(0)
    elif m2_dir == -1:
        in3_b.value(0); in4_b.value(1)
    else:
        in3_b.value(0); in4_b.value(0)

    while True:
        now = time.ticks_ms()

        if m1_dir != 0 and time.ticks_diff(now, start) >= int(m1_time * 1000):
            in1_b.value(0)
            in2_b.value(0)
            m1_dir = 0

        if m2_dir != 0 and time.ticks_diff(now, start) >= int(m2_time * 1000):
            in3_b.value(0)
            in4_b.value(0)
            m2_dir = 0

        if m1_dir == 0 and m2_dir == 0:
            break

        time.sleep_ms(5)

    # استاپ ایمن نهایی
    in1_b.value(0); in2_b.value(0)
    in3_b.value(0); in4_b.value(0)

# ==============================
# API سطح بالا
# ==============================
def gripper_open(t1=0.4, t2=0.4):
    drive_gripper(-1, t1, -1, t2)

def gripper_close(t1=0.4, t2=0.4):
    drive_gripper(1, t1, 1, t2)

# ==============================
# تست
# ==============================
gripper_close(0.3, 0.5)
time.sleep(0.2)
gripper_open(0.3, 0.5)
