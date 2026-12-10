import sys
import glob
import time
import serial
import numpy as np
import matplotlib
matplotlib.use("macosx")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def find_port():
    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    if not ports:
        raise RuntimeError("No Arduino found on /dev/cu.usbmodem*. Close Arduino IDE Serial Monitor and check USB.")
    return ports[0]

PORT = find_port()
BAUD = 115200
log_filename = sys.argv[1] if len(sys.argv) > 1 else None

# Define 3D Aircraft Polygons (Nose pointing +X, Right Wing +Y, Up +Z)
def build_aircraft():
    # Fuselage (pointed nose + rectangular body)
    fuselage = [
        # Top deck & nose
        np.array([[1.1, 0.0, 0.0], [0.5, -0.12, 0.08], [-0.9, -0.10, 0.08], [-0.9, 0.10, 0.08], [0.5, 0.12, 0.08]]),
        # Bottom belly & nose
        np.array([[1.1, 0.0, 0.0], [0.5, -0.12, -0.08], [-0.9, -0.10, -0.08], [-0.9, 0.10, -0.08], [0.5, 0.12, -0.08]]),
        # Left side
        np.array([[1.1, 0.0, 0.0], [0.5, 0.12, 0.08], [-0.9, 0.10, 0.08], [-0.9, 0.10, -0.08], [0.5, 0.12, -0.08]]),
        # Right side
        np.array([[1.1, 0.0, 0.0], [0.5, -0.12, 0.08], [-0.9, -0.10, 0.08], [-0.9, -0.10, -0.08], [0.5, -0.12, -0.08]]),
    ]
    # Main Swept Wings
    wings = [
        np.array([[0.25, 0.10, 0.0], [-0.25, 1.15, 0.04], [-0.48, 1.15, 0.04], [-0.30, 0.10, 0.0]]),   # Left wing
        np.array([[0.25, -0.10, 0.0], [-0.25, -1.15, 0.04], [-0.48, -1.15, 0.04], [-0.30, -0.10, 0.0]]), # Right wing
    ]
    # Horizontal Tail Stabilizers
    h_tail = [
        np.array([[-0.65, 0.08, 0.02], [-0.88, 0.45, 0.04], [-1.02, 0.45, 0.04], [-0.90, 0.08, 0.02]]),
        np.array([[-0.65, -0.08, 0.02], [-0.88, -0.45, 0.04], [-1.02, -0.45, 0.04], [-0.90, -0.08, 0.02]]),
    ]
    # Vertical Tail Fin
    v_tail = [
        np.array([[-0.62, 0.0, 0.08], [-0.92, 0.0, 0.48], [-1.05, 0.0, 0.48], [-0.90, 0.0, 0.08]])
    ]
    return fuselage, wings, h_tail, v_tail

def rotate_verts(verts_list, pitch_deg, roll_deg):
    p = np.radians(pitch_deg)
    r = np.radians(roll_deg)
    # Roll around X, Pitch around Y
    Rx = np.array([[1, 0, 0], [0, np.cos(r), -np.sin(r)], [0, np.sin(r), np.cos(r)]])
    Ry = np.array([[np.cos(p), 0, np.sin(p)], [0, 1, 0], [-np.sin(p), 0, np.cos(p)]])
    R = Ry @ Rx
    return [v @ R.T for v in verts_list]

fuselage, wings, h_tail, v_tail = build_aircraft()

plt.ion()
fig = plt.figure(figsize=(8, 7))
ax = fig.add_subplot(111, projection="3d")
ax.set_xlim([-1.4, 1.4])
ax.set_ylim([-1.4, 1.4])
ax.set_zlim([-1.4, 1.4])
ax.set_xlabel("X (Nose)")
ax.set_ylabel("Y (Wings)")
ax.set_zlabel("Z (Up)")
ax.view_init(elev=22, azim=-55)

poly_fuse = Poly3DCollection(fuselage, facecolors="#1e293b", edgecolors="#0f172a", alpha=0.95)
poly_wing = Poly3DCollection(wings, facecolors="#2563eb", edgecolors="#1d4ed8", alpha=0.90)
poly_htail = Poly3DCollection(h_tail, facecolors="#3b82f6", edgecolors="#1d4ed8", alpha=0.90)
poly_vtail = Poly3DCollection(v_tail, facecolors="#ef4444", edgecolors="#b91c1c", alpha=0.95)

ax.add_collection3d(poly_fuse)
ax.add_collection3d(poly_wing)
ax.add_collection3d(poly_htail)
ax.add_collection3d(poly_vtail)

title_text = ax.set_title("Connecting to Arduino...", fontsize=12, fontweight="bold")

ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2.0)  # Wait for Uno reset & gyro calibration
ser.reset_input_buffer()

csv_file = open(log_filename, "w") if log_filename else None
if csv_file:
    csv_file.write("ms,accPitch,accRoll,gyroPitch,gyroRoll,filtPitch,filtRoll\n")

print(f"Connected to {PORT}. Tilt the breadboard! Close window to stop.")
start_t = time.time()

try:
    while plt.fignum_exists(fig.number):
        while ser.in_waiting:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            parts = line.split(",")
            # Works with both 5-column and 7-column serial formats
            if len(parts) in (5, 7):
                try:
                    vals = [float(x) for x in parts]
                    if csv_file:
                        csv_file.write(line + "\n")
                    filt_pitch, filt_roll = vals[-2], vals[-1]
                except ValueError:
                    continue

                poly_fuse.set_verts(rotate_verts(fuselage, filt_pitch, filt_roll))
                poly_wing.set_verts(rotate_verts(wings, filt_pitch, filt_roll))
                poly_htail.set_verts(rotate_verts(h_tail, filt_pitch, filt_roll))
                poly_vtail.set_verts(rotate_verts(v_tail, filt_pitch, filt_roll))

                elapsed = time.time() - start_t
                title_text.set_text(f"Pitch: {filt_pitch:+.1f}°   Roll: {filt_roll:+.1f}°   t = {elapsed:.1f}s")
        plt.pause(0.015)
except (OSError, serial.SerialException):
    print("Serial disconnected.")
finally:
    if csv_file:
        csv_file.close()
        print(f"Saved {log_filename}")
    ser.close()
