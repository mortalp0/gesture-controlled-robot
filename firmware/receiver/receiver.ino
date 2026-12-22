#include <esp_now.h>
#include <WiFi.h>
#if __has_include("peer.h")
#include "peer.h"
#else
#include "peer.example.h"
#endif

void adelante();
void atras();
void derecha();
void izquierda();
void detener();
void giroHorario(int, int, int);
void giroAntihorario(int, int, int);
void pararMotor(int, int);

constexpr bool enableMotors = false;
struct Message { int control; };
QueueHandle_t incoming;
void OnDataRecv(const uint8_t *mac, const uint8_t *data, int len) {
  if (memcmp(mac, peer, 6) || len != sizeof(Message)) return;
  Message msg;
  memcpy(&msg, data, sizeof(msg));
  xQueueOverwrite(incoming, &msg.control);
}

///////////////////PARAMETROS////////////////
int velocidadMax = 220;

//////////////////////MOTOR DERECHO///////////////////////////////
int velocidadDerecha = velocidadMax; // Ciclo de trabajo 0 - 255
int canal1MotorD = 0;
int canal2MotorD = 1;

//// Puente H L298N ////
const int    IN1 = 26;
const int    IN2 = 25;

//////////////////////MOTOR IZQUIERDO///////////////////////////////
int velocidadIzquierda = velocidadMax; // Ciclo de trabajo 0 - 255
int canal1MotorI = 2;
int canal2MotorI = 3;

//// Puente H L298N ////
const int    IN3 = 33;
const int    IN4 = 32;

// Configuracion de las salidas pwm
const int frecuencia = 10000;
const int resolucion= 8;


void setup()
{
 // Inicializar monitor serie
  Serial.begin(115200);

  WiFi.mode(WIFI_STA);
  incoming = xQueueCreate(1, sizeof(int));
  if (!incoming || esp_now_init() != ESP_OK ||
      esp_now_register_recv_cb(OnDataRecv) != ESP_OK)
    while (true) delay(100);
  if (!enableMotors) return;

  ledcSetup(canal1MotorD, frecuencia, resolucion);
  ledcAttachPin(IN1,canal1MotorD);

  ledcSetup(canal2MotorD, frecuencia, resolucion);
  ledcAttachPin(IN2,canal2MotorD);

  ledcSetup(canal1MotorI, frecuencia, resolucion);
  ledcAttachPin(IN3,canal1MotorI);

  ledcSetup(canal2MotorI, frecuencia, resolucion);
  ledcAttachPin(IN4,canal2MotorI);

  pararMotor(canal1MotorD,canal2MotorD);
  pararMotor(canal1MotorI,canal2MotorI);

}

void loop() {
  int command = 5;
  if (xQueueReceive(incoming, &command, pdMS_TO_TICKS(600)) != pdTRUE ||
      command < 1 || command > 5) command = 5;
  if (enableMotors) {
    switch (command) {
      case 1: adelante(); break;
      case 2: atras(); break;
      case 3: derecha(); break;
      case 4: izquierda(); break;
      default: detener();
    }
  }
  Serial.println(command);
}

void adelante()
{
  giroHorario(canal1MotorD,canal2MotorD,velocidadDerecha);
  giroAntihorario(canal1MotorI,canal2MotorI,velocidadIzquierda);
}

void atras()
{
  giroAntihorario(canal1MotorD,canal2MotorD,velocidadDerecha);
  giroHorario(canal1MotorI,canal2MotorI,velocidadIzquierda);
}

void derecha()
{
  giroAntihorario(canal1MotorD,canal2MotorD,velocidadDerecha);
  giroAntihorario(canal1MotorI,canal2MotorI,velocidadIzquierda);
}

void izquierda()
{
  giroHorario(canal1MotorD,canal2MotorD,velocidadDerecha);
  giroHorario(canal1MotorI,canal2MotorI,velocidadIzquierda);
}

void detener()
{
  pararMotor(canal1MotorD,canal2MotorD);
  pararMotor(canal1MotorI,canal2MotorI);
}


void giroHorario(int canal1, int canal2, int cv)
{
  ledcWrite(canal1,cv);
  ledcWrite(canal2,0);
}

void giroAntihorario(int canal1, int canal2, int cv)
{
  ledcWrite(canal1,0);
  ledcWrite(canal2,cv);
}

void pararMotor(int canal1, int canal2)
{
  ledcWrite(canal1,0);
  ledcWrite(canal2,0);
}
