#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>

#include <esp_now.h>
#include <WiFi.h>

Adafruit_MPU6050 mpu;

#include "classifier.h"
#if __has_include("peer.h")
#include "peer.h"
#else
#include "peer.example.h"
#endif

esp_now_peer_info_t peerInfo = {};
struct Message { int control; };
Message comandos;

void setup() {
  Serial.begin(115200);
  if (!mpu.begin()) while (true) delay(100);
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  WiFi.mode(WIFI_STA);
  memcpy(peerInfo.peer_addr, peer, 6);
  if (esp_now_init() != ESP_OK || esp_now_add_peer(&peerInfo) != ESP_OK)
    while (true) delay(100);
}

void loop() {
  sensors_event_t a, g, t;
  comandos.control = 5;
  if (mpu.getEvent(&a, &g, &t)) {
    comandos.control = classifyGesture(a.acceleration.x, a.acceleration.y, a.acceleration.z);
  }
  Serial.println(comandos.control);
  esp_now_send(peer, reinterpret_cast<const uint8_t *>(&comandos), sizeof(comandos));
  delay(200);
}
