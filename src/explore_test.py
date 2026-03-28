from machine import Pin, I2C, PWM
from raw_apds9960 import RawAPDS9960
from color_apds9960 import ColorAPDS9960
import time
import uos
import _thread

# پین‌های سنسور SRF05
trig = Pin(18, Pin.OUT)
echo = Pin(19, Pin.IN)

# =========================
# تابع گریپر
# =========================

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


def gripper_open(t1=0.4, t2=0.4):
    drive_gripper(-1, t1, -1, t2)


def gripper_close(t1=0.4, t2=0.4):
    drive_gripper(1, t1, 1, t2)


# =========================
# پین‌های گریپر
# =========================
en1_b = Pin(8, Pin.OUT)
en1_b.value(1)
in1_b = Pin(9, Pin.OUT)
in2_b = Pin(10, Pin.OUT)
in3_b = Pin(6, Pin.OUT)
in4_b = Pin(2, Pin.OUT)
en2_b = Pin(7, Pin.OUT)
en2_b.value(1)

# =========================
# تنظیمات
# =========================
CSV_FILE = "grid_colors.csv"
color_detected = None
movement_lock = _thread.allocate_lock()
CELL_SIZE_CM = 20  # اندازه هر سلول به سانتی‌متر
OBSTACLE_DISTANCE = 15  # فاصله برای تشخیص مانع (سانتی‌متر)

# تابع اندازه‌گیری فاصله با سنسور SRF05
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

# =========================
# LED مشکی / چشمک
# =========================
led = Pin(25, Pin.OUT)
led.value(0)

def handle_led(color):
    if color == 'Black':
        led.value(1)  # روشن ثابت
    elif color in ['Red', 'Green']:
        for _ in range(2):  # دو چشمک کوتاه
            led.value(1)
            time.sleep(0.2)
            led.value(0)
            time.sleep(0.2)
    else:
        led.value(0)  # خاموش برای بقیه رنگ‌ها

# =========================
# کلاس موتور PWM با سرعت متفاوت
# =========================
class MotorPWM:
    def __init__(self, en_pin, in1_pin, in2_pin, motorSpeed, freq=1000):
        self.in1 = Pin(in1_pin, Pin.OUT)
        self.in2 = Pin(in2_pin, Pin.OUT)
        self.en = PWM(Pin(en_pin))
        self.en.freq(freq)
        self.en.duty_u16(0)
        self.speed = motorSpeed

    def forward(self):
        self.in1.value(1)
        self.in2.value(0)
        self.en.duty_u16(self.speed)

    def backward(self):
        self.in1.value(0)
        self.in2.value(1)
        self.en.duty_u16(self.speed)

    def stop(self):
        self.en.duty_u16(0)
        self.in1.value(0)
        self.in2.value(0)

# =========================
# موتور‌ها با سرعت متفاوت
# =========================
left_motor = MotorPWM(13, 12, 5, 20000)
right_motor = MotorPWM(15, 14, 11, 18500)

# =========================
# سنسور رنگ
# =========================
i2c = I2C(0, scl=Pin(17), sda=Pin(16))
raw_sensor = RawAPDS9960(i2c)
color_sensor = ColorAPDS9960(raw_sensor)

# =========================
# حرکت‌ها با زمان‌بندی تو
# =========================
def move_one_cell():
    left_motor.forward()
    right_motor.forward()
    # زمان حرکت بر اساس اندازه سلول
    # فرض می‌کنیم سرعت ربات 5 سانتی‌متر بر ثانیه است
    move_time = CELL_SIZE_CM / 10
    time.sleep(move_time)
    left_motor.stop()
    right_motor.stop()
    time.sleep(0.6)

def turn_left():
    left_motor.backward()
    right_motor.forward()
    time.sleep(5.5)
    left_motor.stop()
    right_motor.stop()

def turn_right():
    left_motor.forward()
    right_motor.backward()
    time.sleep(5.5)
    left_motor.stop()
    right_motor.stop()

def go_to_next_row(row_direction):
    if row_direction == 'right':
        turn_right()
        move_one_cell()
        turn_right()
    else:
        turn_left()
        move_one_cell()
        turn_left()

# =========================
# ایجاد فایل CSV و اضافه کردن header
# =========================
try:
    uos.stat(CSV_FILE)
    file_exists = True
except OSError:
    file_exists = False

with open(CSV_FILE, 'a') as f:
    if not file_exists:
        f.write("row,col,color\n")

# =========================
# توابع برای threadها
# =========================

def color_detection_thread():
    global color_detected
    while True:
        color_readings = []
        
        # گرفتن چند نمونه از رنگ
        for _ in range(5):
            result = color_sensor.detect_color()
            color = result['color_name'] if result else 'Unknown'
            color_readings.append(color)
            time.sleep(0.3)
        
        # تحلیل نمونه‌ها
        if len(color_readings) > 0:
            # بررسی اینکه آیا اکثر نمونه‌ها یک رنگ هستند
            most_common_color = max(set(color_readings), key=color_readings.count)
            if color_readings.count(most_common_color) >= 3:
                color_detected = most_common_color
            else:
                color_detected = 'Unknown'
        else:
            color_detected = 'Unknown'
        
        time.sleep(0.5)

def movement_thread():
    global color_detected
    current_row = 0
    current_col = 0
    row_dir = 'right'
    
    # شروع حرکت پیوسته
    left_motor.forward()
    right_motor.forward()
    
    start_time = time.ticks_ms()
    last_cell_time = start_time
    cell_move_time = CELL_SIZE_CM / 15 * 1000  # زمان حرکت به میلی‌ثانیه
    
    while current_row < GRID:
        # بررسی مانع
        distance = distance_cm()
        if distance <= OBSTACLE_DISTANCE:
            print(f"Obstacle detected at distance: {distance} cm")
            
            # توقف موتورها
            left_motor.stop()
            right_motor.stop()
            time.sleep(0.5)
            
            # تغییر مسیر
            if row_dir == 'right':
                # چرخش به چپ
                turn_left()
                row_dir = 'left'
            else:
                # چرخش به راست
                turn_right()
                row_dir = 'right'
            
            # شروع حرکت پیوسته مجدد
            left_motor.forward()
            right_motor.forward()
            last_cell_time = time.ticks_ms()
            continue
        
        # بررسی زمان برای حرکت به خانه بعدی
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, last_cell_time) >= cell_move_time:
            # ثبت رنگ برای خانه فعلی
            color_samples = []
            for _ in range(3):
                color_samples.append(color_detected)
                time.sleep(0.2)
            
            if len(color_samples) > 0:
                most_common_color = max(set(color_samples), key=color_samples.count)
                if color_samples.count(most_common_color) >= 2:
                    color = most_common_color
                else:
                    color = 'Unknown'
            else:
                color = 'Unknown'
            
            grid_colors[current_row][current_col] = color
            print(f"Cell ({current_row},{current_col}) -> {color}")
            
            # LED
            handle_led(color)
            
            # عملکرد گریپر برای رنگ سبز
            if color == 'Green':
                gripper_close(0.3, 0.5)
                time.sleep(0.5)
                gripper_open(0.3, 0.5)
                time.sleep(0.5)
            
            # ذخیره CSV
            with open(CSV_FILE, 'a') as f:
                f.write(f"{current_row},{current_col},{color}\n")
            
            # حرکت به خانه بعدی
            if row_dir == 'right':
                if current_col < GRID - 1:
                    current_col += 1
                else:
                    # توقف موتورها برای چرخش
                    left_motor.stop()
                    right_motor.stop()
                    time.sleep(0.5)
                    
                    # رفتن به ردیف بعدی
                    if current_row < GRID - 1:
                        current_row += 1
                        row_dir = 'left'
                        go_to_next_row('right')
                        
                        # شروع حرکت پیوسته مجدد
                        left_motor.forward()
                        right_motor.forward()
            else:
                if current_col > 0:
                    current_col -= 1
                else:
                    # توقف موتورها برای چرخش
                    left_motor.stop()
                    right_motor.stop()
                    time.sleep(0.5)
                    
                    # رفتن به ردیف بعدی
                    if current_row < GRID - 1:
                        current_row += 1
                        row_dir = 'right'
                        go_to_next_row('left')
                        
                        # شروع حرکت پیوسته مجدد
                        left_motor.forward()
                        right_motor.forward()
            
            last_cell_time = time.ticks_ms()
    
    # توقف موتورها پس از اتمام
    left_motor.stop()
    right_motor.stop()

# =========================
# پیمایش Grid 5x5
# =========================
GRID = 5
grid_colors = [['' for _ in range(GRID)] for _ in range(GRID)]

try:
    # شروع thread برای تشخیص رنگ
    _thread.start_new_thread(color_detection_thread, ())
    
    # شروع thread برای حرکت
    movement_thread()

except KeyboardInterrupt:
    pass
finally:
    left_motor.stop()
    right_motor.stop()
    led.value(0)

# نمایش نهایی
print("Final grid:")
for r in grid_colors:
    print(r)
print(f"Grid saved to {CSV_FILE}")

