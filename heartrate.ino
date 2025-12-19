#include <Wire.h>
#include "MAX30105.h"
#include "heartRate.h"

MAX30105 sensor;

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);  // SDA = 21, SCL = 22

  if (!sensor.begin(Wire, I2C_SPEED_FAST)) {
    Serial.println("MAX30102 not found.");
    while (1);
  }

  Serial.println("Sensor found!");
  sensor.setup(); // Default settings
  sensor.setPulseAmplitudeRed(0x0A); // Turn on Red LED
}

void loop() {
  long irValue = sensor.getIR();

  if (irValue > 50000) {
    Serial.print("IR: ");
    Serial.println(irValue);
  } else {
    Serial.println("No finger detected");
  }
  
  delay(100);
}

