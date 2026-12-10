import sys, glob, serial

outfile = sys.argv[1]
ports = sorted(glob.glob("/dev/cu.usbmodem*"))
if not ports:
    raise RuntimeError("No Arduino found. Check USB and close Arduino Serial Monitor.")

ser = serial.Serial(ports[0], 115200, timeout=2)
print(f"Connected to {ports[0]}. Keep board flat and still for 2s calibration...")

rows = 0
with open(outfile, "w") as f:
    while True:
        line = ser.readline().decode("utf-8", errors="ignore").strip()
        if not line:
            if rows > 100:
                break
            continue
        if line.startswith("ms,") or line[0].isdigit():
            f.write(line + "\n")
            rows += 1
            if rows % 250 == 0:
                print(f"Captured {rows // 50}s / 70s...")

ser.close()
print(f"Done! Saved {rows} lines to {outfile}")
