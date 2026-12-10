#include <Wire.h>
#include <LiquidCrystal.h>

LiquidCrystal lcd(9, 8, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int MPU = 0x68;
const float ALPHA = 0.98;
const unsigned long LOOP_US = 20000;   // 50 Hz
const unsigned long LOG_MS = 70000;    // 70 s per run

float gxBias = 0, gyBias = 0;
float pitch, roll;
float gyroPitch, gyroRoll;
unsigned long lastMicros, startMs, lastLcd = 0;

int16_t read16() {
  int16_t hi = Wire.read();
  int16_t lo = Wire.read();
  return (hi << 8) | lo;
}

void readMPU(float &ax, float &ay, float &az, float &gx, float &gy) {
  Wire.beginTransmission(MPU);
  Wire.write(0x3B);
  Wire.endTransmission(false);
  Wire.requestFrom(MPU, 14, true);
  ax = read16() / 16384.0;
  ay = read16() / 16384.0;
  az = read16() / 16384.0;
  read16();
  gx = read16() / 131.0;
  gy = read16() / 131.0;
  read16();
}

void setup() {
  Serial.begin(115200);
  lcd.begin(16, 2);
  lcd.print("Calibrating...");
  lcd.setCursor(0, 1);
  lcd.print("Keep board still");

  Wire.begin();
  Wire.beginTransmission(MPU);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission(true);

  float ax, ay, az, gx, gy;
  for (int i = 0; i < 200; i++) {
    readMPU(ax, ay, az, gx, gy);
    gxBias += gx;
    gyBias += gy;
    delay(10);
  }
  gxBias /= 200;
  gyBias /= 200;

  readMPU(ax, ay, az, gx, gy);
  roll  = gyroRoll  = atan2(ay, az) * 180.0 / PI;
  pitch = gyroPitch = atan2(-ax, sqrt(ay * ay + az * az)) * 180.0 / PI;

  Serial.println("ms,accPitch,accRoll,gyroPitch,gyroRoll,filtPitch,filtRoll");
  lcd.clear();
  lastMicros = micros();
  startMs = millis();
}

void loop() {
  while (micros() - lastMicros < LOOP_US) {}
  unsigned long now = micros();
  float dt = (now - lastMicros) / 1000000.0;
  lastMicros = now;

  float ax, ay, az, gx, gy;
  readMPU(ax, ay, az, gx, gy);

  float accRoll  = atan2(ay, az) * 180.0 / PI;
  float accPitch = atan2(-ax, sqrt(ay * ay + az * az)) * 180.0 / PI;

  gx -= gxBias;
  gy -= gyBias;

  gyroRoll  += gx * dt;
  gyroPitch += gy * dt;

  roll  = ALPHA * (roll  + gx * dt) + (1 - ALPHA) * accRoll;
  pitch = ALPHA * (pitch + gy * dt) + (1 - ALPHA) * accPitch;

  Serial.print(millis() - startMs); Serial.print(",");
  Serial.print(accPitch);           Serial.print(",");
  Serial.print(accRoll);            Serial.print(",");
  Serial.print(gyroPitch);          Serial.print(",");
  Serial.print(gyroRoll);           Serial.print(",");
  Serial.print(pitch);              Serial.print(",");
  Serial.println(roll);

  if (millis() - lastLcd >= 200) {
    lastLcd = millis();
    lcd.setCursor(0, 0);
    lcd.print("P:"); lcd.print(pitch, 1);
    lcd.print(" R:"); lcd.print(roll, 1);
    lcd.print("    ");
    lcd.setCursor(0, 1);
    lcd.print("REC ");
    lcd.print((millis() - startMs) / 1000);
    lcd.print("/70s   ");
  }

  if (millis() - startMs >= LOG_MS) {
    lcd.clear();
    lcd.print("Done!");
    lcd.setCursor(0, 1);
    lcd.print("Stop capture");
    while (1);
  }
}
