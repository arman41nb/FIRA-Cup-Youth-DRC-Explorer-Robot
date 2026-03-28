# FIRA Youth DRC Explorer Robot

Autonomous four-wheel explorer robot built on **Raspberry Pi Pico** with **MicroPython**, designed for the [FIRA Youth Disaster Relief Challenge (DRC) Explorer](https://www.firaworld.org/) competition.

The robot navigates a grid arena autonomously, detects colored tiles using an APDS9960 sensor, avoids obstacles and edges with an SRF05 ultrasonic sensor, and picks up rescue packs with a dual-motor gripper.

---

## Hardware

| Component | Details |
|---|---|
| **MCU** | Raspberry Pi Pico (RP2040) |
| **Motor Driver** | 2× L293D (1 for drive, 1 for gripper) |
| **Drive Motors** | 4× DC motors (2 per side, differential drive) |
| **Gripper Motors** | 2× DC motors (open/close mechanism) |
| **Ultrasonic Sensor** | SRF05 — obstacle & edge detection |
| **Color Sensor** | APDS9960 (I2C) — RGB color detection |
| **LED** | Onboard LED (GP25) — status indicator |
| **Power** | Battery pack |

### Pin Mapping

#### Drive Motors (L293D #1)
| Signal | Pico Pin |
|---|---|
| Left Motor EN (PWM) | GP13 |
| Left Motor IN1 | GP12 |
| Left Motor IN2 | GP5 |
| Right Motor EN (PWM) | GP15 |
| Right Motor IN1 | GP14 |
| Right Motor IN2 | GP11 |

#### Gripper Motors (L293D #2)
| Signal | Pico Pin |
|---|---|
| Motor 1 EN | GP8 |
| Motor 1 IN1 | GP9 |
| Motor 1 IN2 | GP10 |
| Motor 2 EN | GP7 |
| Motor 2 IN3 | GP6 |
| Motor 2 IN4 | GP2 |

#### Sensors
| Sensor | Pico Pin |
|---|---|
| SRF05 TRIG | GP18 |
| SRF05 ECHO | GP19 |
| APDS9960 SDA | GP16 |
| APDS9960 SCL | GP17 |

#### Indicator
| Component | Pico Pin |
|---|---|
| LED | GP25 |

---

## Project Structure

```
├── APDS9960.py                      # APDS9960 low-level driver (raw + rule-based detection)
├── raw_apds9960.py                  # Minimal APDS9960 driver (raw readings only)
├── color_apds9960.py                # Calibrated color detection (Euclidean distance)
├── calibration.py                   # Interactive calibration tool (CLI)
├── calibration.json                 # Saved calibration data (JSON)
├── calibration.csv                  # Saved calibration data (CSV)
├── explore_test.py                  # Main exploration & grid navigation algorithm
├── pwm_motor_test.py                # PWM motor speed ramp test
├── srf05_test.py                    # SRF05 ultrasonic distance test
├── gripper_test.py                  # Gripper open/close test
├── raw_apds9960_test.py             # Raw APDS9960 reading test
├── color_apds9960_test.py           # Calibrated color detection test
├── fira_youth_drc_explorer_2025_rules_for_ai_agent.md  # Competition rules (Farsi)
├── bottomlayer.png                  # Robot bottom layer photo
├── image.png                        # Robot photo
├── Screenshot (145).png             # Screenshot
└── Screenshot (146).png             # Screenshot
```

---

## Setup

### 1. Install MicroPython on Pico

1. Download the latest **MicroPython .uf2** for Raspberry Pi Pico from [micropython.org](https://micropython.org/download/RPI_PICO/)
2. Hold the **BOOTSEL** button on the Pico and connect via USB
3. Drag and drop the `.uf2` file onto the `RPI-RP2` drive

### 2. Upload Files

Use [Thonny IDE](https://thonny.org/) or [ampy](https://github.com/scientifichackers/ampy) to upload the `.py` files to the Pico:

```bash
# Using ampy
ampy --port COM3 put raw_apds9960.py
ampy --port COM3 put APDS9960.py
ampy --port COM3 put color_apds9960.py
ampy --port COM3 put calibration.py
ampy --port COM3 put explore_test.py
# ... upload other files as needed
```

Or open the files in **Thonny** and save them directly to the Pico.

### 3. Calibrate the Color Sensor

Before running the main program, calibrate the APDS9960 sensor:

```bash
# In Thonny REPL or any serial terminal, run:
import calibration
```

Follow the on-screen prompts to calibrate each color (Black, White, Red, Green, Blue, Yellow). The calibration data is saved to `calibration.json` and `calibration.csv` on the Pico.

### 4. Run the Robot

```bash
# In Thonny REPL:
import explore_test
```

---

## How It Works

### Grid Exploration Algorithm

The robot performs a **serpentine (zigzag) scan** of a 5×5 grid:

1. **Move forward** one cell at a time
2. **Detect color** using APDS9960 (multi-sample voting)
3. **Log color** to `grid_colors.csv` on the Pico
4. **Handle events**:
   - **Black tile** → LED on (solid)
   - **Red/Green tile** → LED blink (2 short flashes)
   - **Green tile (Pharmacy)** → Gripper close/open to pick up rescue pack
5. **Obstacle detected** (SRF05 distance ≤ 15cm) → Turn around, switch row direction
6. At the end of each row → Turn and advance to the next row

### Color Detection

Color detection uses a **calibrated Euclidean distance** approach:

1. The APDS9960 reads raw R, G, B, Clear values
2. The reading is compared against stored calibration vectors
3. The closest match (minimum Euclidean distance) determines the detected color

### Gripper Control

The gripper uses two DC motors controlled via the second L293D:
- `gripper_close(t1, t2)` — closes both gripper arms
- `gripper_open(t1, t2)` — opens both gripper arms
- Timing parameters control how long each motor runs

### Motor Speed Calibration

Drive motors run at slightly different PWM duty cycles to compensate for mechanical differences:
- Left motor: 20000 duty
- Right motor: 18500 duty

---

## Testing Individual Components

Each module has a standalone test script:

| Test | Command | Description |
|---|---|---|
| Motor PWM | `import pwm_motor_test` | Speed ramp up/hold/down |
| Ultrasonic | `import srf05_test` | Continuous distance reading |
| Gripper | `import gripper_test` | Close then open |
| Raw Color | `import raw_apds9960_test` | Raw RGB+Clear values |
| Calibrated Color | `import color_apds9960_test` | Named color detection |

---

## Competition Context

This robot is designed for the **FIRA Youth DRC Explorer 2025** challenge. The arena consists of 30×30cm tiles (5×5 to 7×7 grid) with:

- **Pharmacy** (green tile) — source of rescue packs
- **Victims** (red circles) — delivery targets
- **Dangerous tiles** (yellow) — must be avoided (U19 category)
- **Silver line** — arena boundary (crossing = penalty)

The full competition rules are available in [`fira_youth_drc_explorer_2025_rules_for_ai_agent.md`](fira_youth_drc_explorer_2025_rules_for_ai_agent.md).

---

## Images

![Bottom Layer](bottomlayer.png)

![Robot](image.png)

![Screenshot 145](Screenshot%20(145).png)

![Screenshot 146](Screenshot%20(146).png)

---

## License

This project is for educational and competition purposes.
