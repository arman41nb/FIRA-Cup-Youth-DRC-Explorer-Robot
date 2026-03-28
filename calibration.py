from machine import I2C, Pin
from raw_apds9960 import RawAPDS9960
import time
import math
import json
import uos

class CalibratedColorSensor:
    def __init__(self, raw_sensor, json_file="calibration.json", csv_file="calibration.csv"):
        self.sensor = raw_sensor
        self.json_file = json_file
        self.csv_file = csv_file
        self.calibration = {}
        # بارگذاری کالیبراسیون قبلی اگر موجود بود
        try:
            with open(self.json_file, 'r') as f:
                self.calibration = json.load(f)
                print("Previous calibration loaded.")
        except OSError:
            print("No previous calibration found.")

    def calibrate_color(self, color_name, samples=5, delay=0.5):
        print(f"Calibrating {color_name}... place sensor on the color and press Enter to start")
        input("Press Enter to start calibration...")
        r_total = g_total = b_total = c_total = 0
        for i in range(samples):
            raw = self.sensor.read_color()
            r_total += raw['red']
            g_total += raw['green']
            b_total += raw['blue']
            c_total += raw['clear']
            time.sleep(delay)
        self.calibration[color_name] = {
            'red': r_total / samples,
            'green': g_total / samples,
            'blue': b_total / samples,
            'clear': c_total / samples
        }
        print(f"{color_name} calibrated:", self.calibration[color_name])

    def save_calibration_json(self):
        with open(self.json_file, 'w') as f:
            json.dump(self.calibration, f)
        print(f"Calibration saved to {self.json_file}")

    def save_calibration_csv(self):
        header = "color,red,green,blue,clear\n"
        lines = []
        # اگر فایل موجود است، داده‌ها را می‌خوانیم و آپدیت می‌کنیم
        existing = {}
        try:
            with open(self.csv_file, 'r') as f:
                f.readline()  # skip header
                for line in f:
                    parts = line.strip().split(',')
                    existing[parts[0]] = parts[1:]
        except OSError:
            pass

        # به‌روزرسانی یا اضافه کردن مقادیر جدید
        for color_name, values in self.calibration.items():
            existing[color_name] = [str(values['red']), str(values['green']), str(values['blue']), str(values['clear'])]

        # نوشتن مجدد CSV
        with open(self.csv_file, 'w') as f:
            f.write(header)
            for color_name, vals in existing.items():
                f.write(f"{color_name},{','.join(vals)}\n")
        print(f"Calibration saved to {self.csv_file}")

    def detect_color(self):
        raw = self.sensor.read_color()
        if not self.calibration:
            return None
        min_distance = float('inf')
        detected_color = None
        for color_name, calib in self.calibration.items():
            dist = self._distance(raw, calib)
            if dist < min_distance:
                min_distance = dist
                detected_color = color_name
        return {'raw': raw, 'color_name': detected_color}

    def _distance(self, raw, calib):
        return math.sqrt(
            (raw['red'] - calib['red'])**2 +
            (raw['green'] - calib['green'])**2 +
            (raw['blue'] - calib['blue'])**2 +
            (raw['clear'] - calib['clear'])**2
        )

# ====== مثال استفاده CLI ======
i2c = I2C(0, scl=Pin(17), sda=Pin(16))
raw_sensor = RawAPDS9960(i2c)
sensor = CalibratedColorSensor(raw_sensor)

available_colors = ['Black', 'White', 'Red', 'Green', 'Blue', 'Yellow']

while True:
    print("\nAvailable colors for calibration:")
    for i, color in enumerate(available_colors):
        print(f"{i+1}. {color}")
    choice = input("Select a color number to calibrate (or 'q' to quit): ")
    if choice.lower() == 'q':
        break
    if not choice.isdigit() or int(choice) < 1 or int(choice) > len(available_colors):
        print("Invalid choice")
        continue
    selected_color = available_colors[int(choice)-1]
    sensor.calibrate_color(selected_color)
    sensor.save_calibration_json()
    sensor.save_calibration_csv()
    print("Calibration saved!")

    result = sensor.detect_color()
    print("Current color reading:", result)
