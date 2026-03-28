from raw_apds9960 import RawAPDS9960
import math
import json

class ColorAPDS9960:
    def __init__(self, raw_sensor: RawAPDS9960, calib_file="calibration.json"):
        self.sensor = raw_sensor
        self.calibration = {}
        self.load_calibration(calib_file)

    def load_calibration(self, filename="calibration.json"):
        """بارگذاری داده‌های کالیبراسیون از فایل JSON"""
        try:
            with open(filename, 'r') as f:
                self.calibration = json.load(f)
            print(f"Calibration loaded from {filename}")
        except OSError:
            print("Calibration file not found, please calibrate first.")
            self.calibration = {}

    def detect_color(self):
        """تشخیص رنگ فعلی بر اساس داده خام و کالیبراسیون"""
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
        """محاسبه فاصله اقلیدسی بین داده خام و رنگ کالیبره شده"""
        return math.sqrt(
            (raw['red'] - calib['red'])**2 +
            (raw['green'] - calib['green'])**2 +
            (raw['blue'] - calib['blue'])**2 +
            (raw['clear'] - calib['clear'])**2
        )
