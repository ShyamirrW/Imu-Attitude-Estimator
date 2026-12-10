# 6-DOF IMU Attitude Estimator & Real-Time 3D Visualizer

Real-time pitch and roll estimation on an Arduino Uno using an MPU-6050 6-axis IMU, a 50 Hz complementary filter, a 16x2 LCD readout, and a live 3D Python aircraft visualizer.

![Real-Time 3D Attitude Demo](media/demo.gif)

## System Architecture
- **Sensor Fusion (C++ / Arduino):** Reads raw 3-axis accelerometer and gyroscope registers over **I2C** (`0x68`) at 50 Hz (`dt = 20 ms`), runs a 200-sample startup gyro bias calibration, and fuses high-pass filtered gyro integration with low-pass filtered accelerometer tilt angles ($\alpha = 0.98$).
- **Embedded Display:** Outputs live filtered pitch and roll angles at 5 Hz to a 16x2 HD44780 LCD in 4-bit parallel mode.
- **Telemetry & 3D Visualization (Python):** Streams comma-separated attitude telemetry over **UART** (`115200 baud`) to a Python (`PySerial`, `NumPy`, `Pandas`, `Matplotlib`) pipeline for real-time 3D aircraft orientation rendering and automated CSV drift/accuracy analysis.

## Hardware Pinout

| Component | Pin | Arduino Uno | Bus / Function |
| :--- | :--- | :--- | :--- |
| **MPU-6050 (GY-521)** | `VCC` / `GND` | `5V` / `GND` | Power |
| **MPU-6050 (GY-521)** | `SDA` / `SCL` | `A4` / `A5` | I2C Data & Clock |
| **16x2 LCD** | `RS` / `E` | `D9` / `D8` | Control (SPI pins `D10–D13` kept free) |
| **16x2 LCD** | `D4–D7` | `D5–D2` | 4-Bit Data Bus |

## Empirical Validation Results

![Stationary Pitch Drift Comparison](media/pitch_still.png)

| Metric | Raw Gyroscope | Complementary Filter ($\alpha = 0.98$) | Improvement / Result |
| :--- | :--- | :--- | :--- |
| **Stationary Pitch Drift (70 s)** | `-0.73 deg/min` | `-0.01 deg/min` | **98.6% drift reduction** |
| **Stationary Pitch Noise (Std Dev)** | `0.22 deg` | `0.02 deg` | **11x noise reduction** |
| **Static Tilt Accuracy (0°–45°)** | — | `2.08 deg` zero-referenced RMS error | `3.04 deg` raw RMS error |

## Repository Structure
- `firmware/imu_attitude_lcd.ino` — Arduino Uno C++ complementary filter & LCD firmware
- `analysis/animate.py` — Real-time 3D swept-wing aircraft visualizer over UART
- `analysis/capture.py` — Automated 70-second USB serial CSV data logger
- `analysis/analyze.py` — Drift slope and static RMS angle error validation script
- `data/` — Captured stationary (`still.csv`) and step-tilt (`angles.csv`) telemetry logs
- `media/` — Drift plots, 3D demo animation, and breadboard setup visuals

## Quick Start
1. Flash `firmware/imu_attitude_lcd.ino` to the Arduino Uno at `115200` baud.
2. Close the Arduino Serial Monitor and launch the 3D visualizer:
   ```bash
   pip install pyserial numpy matplotlib
   python analysis/animate.py

```
