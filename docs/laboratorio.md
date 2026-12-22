# Guía del laboratorio

## Compilación

Desde la raíz del repositorio, en un entorno de Python con las dependencias de requirements.txt instaladas, ejecuta estos comandos.

```sh
python -m pip install platformio
python -m platformio run
```

[platformio.ini](../platformio.ini) define la placa ESP32 Dev Module y cuatro entornos. Para compilar solo el emisor usa `python -m platformio run -e transmitter`. Los binarios quedan por defecto en `.pio/build/<entorno>/firmware.bin`. Compilar no carga programas en las placas.

Sin archivos locales peer.h se utiliza la dirección de ejemplo (todos ceros). Para comunicar las placas, configura las direcciones y vuelve a compilar. No publiques los archivos peer.h.

### Reproducir los parámetros

`python export_model.py` regenera [centroids.h](../firmware/transmitter/centroids.h) usando solo las 459 filas de entrenamiento de baseline.py. El clasificador C++ usa float y evita la raíz cuadrada al comparar distancias. La prueba siguiente requiere un compilador C++ local y compara las 574 órdenes con NumPy.

```sh
g++ -std=c++11 tests/replay.cpp -o replay
python check_cpp.py ./replay
```

En Windows usa `replay.exe` en ambos comandos. La comprobación en computadora no evalúa el sensor ni el enlace inalámbrico.

## Placas y diagnóstico

El código está orientado al ESP32 clásico y a la API de Arduino-ESP32 2.x (callback de recepción antiguo y PWM por canal). Se necesitan Adafruit MPU6050, Adafruit Unified Sensor y Adafruit BusIO. La captura usa Bluetooth Classic SPP. El montaje físico de esta edición queda pendiente de validación.

1. Mantén desconectados el controlador de potencia y los motores. Carga [address.ino](../firmware/address/address.ino) en cada placa y lee la MAC de estación a 115200 baudios.
2. En cada carpeta, [transmitter](../firmware/transmitter/) y [receiver](../firmware/receiver/), copia `peer.example.h` como `peer.h`. Sustituye los seis ceros por los bytes hexadecimales de la **otra** placa. Git ignora ambos archivos locales.
3. Conecta el MPU6050 por I²C al emisor. Comprueba la orientación del sensor. Usa el mismo canal Wi-Fi en ambas placas. Carga cada sketch y compara los dos monitores serie a 115200 baudios.
4. El emisor clasifica aproximadamente cada 200 ms. El receptor filtra por dirección y tamaño, y selecciona la orden 5 tras 600 ms sin recibir comandos o ante un valor fuera de rango. La comunicación no está cifrada. El filtro de origen no autentica al emisor.

El código histórico asigna IN1, IN2, IN3 e IN4 del L298N a GPIO 26, 25, 33 y 32. El modo de diagnóstico omite el PWM. La pérdida de enlace y una clasificación equivocada son fallos distintos. La espera de 600 ms no corrige órdenes erróneas repetidas.

## Datos y captura opcional

Cada fila de P.npy contiene aceleraciones X, Y, Z en m/s². T.npy contiene una etiqueta por fila. La orden transmitida equivale a la etiqueta más uno.

| Archivo | Etiqueta | Orden | Gesto | Filas |
|---|---:|---:|---|---:|
| P1.npy | 0 | 1 | Adelante | 139 |
| P2.npy | 1 | 2 | Atrás | 122 |
| P3.npy | 2 | 3 | Derecha | 138 |
| P4.npy | 3 | 4 | Izquierda | 85 |
| P5.npy | 4 | 5 | Detener | 90 |

Para capturar otra sesión, carga [capture.ino](../firmware/capture/capture.ino), empareja SensorMPU6050 y usa el puerto asignado por tu sistema. La interfaz requiere Tkinter. Con el entorno activo, desde la raíz:

```powershell
python -m pip install -r capture/requirements.txt
$env:ROBOT_PORT = "COM4"  # Ejemplo
Set-Location capture
python Recoleccion_de_datos.py
Set-Location ..
```

Usa nombres nuevos sin extensión. La interfaz guarda archivos NPY en el directorio actual y puede sobrescribir nombres repetidos. Las nuevas capturas quedan fuera del conjunto de referencia.

## Entrenamiento opcional de la red histórica

En un entorno independiente con Python 3.11 o 3.12:

```sh
python -m pip install -r training/requirements.txt
python training/train.py
```

El script separa prueba y validación antes de ajustar el escalador. Entrena una capa oculta de dos neuronas ReLU y una salida softmax de cinco clases durante 1000 épocas. Muestra curvas e imprime parámetros para Arduino. No modifica el firmware. Conserva juntos pesos, sesgos y normalización de cada ejecución. La partición de TensorFlow es independiente de la usada por baseline.py.


## Verificación local

Compilación y enlace con PlatformIO Espressif32 6.10.0, Arduino-ESP32 2.0.17 y placa esp32dev. Se generaron los cuatro archivos firmware.bin con las direcciones de ejemplo.

| Entorno | RAM estática | Flash de aplicación | Resultado |
|---|---:|---:|---|
| transmitter | 13,4 % | 57,9 % | Compilado |
| receiver | 13,3 % | 55,4 % | Compilado |
| capture | 12,2 % | 84,4 % | Compilado |
| address | 13,2 % | 55,2 % | Compilado |

La prueba local del mismo encabezado C++ que usa el emisor produjo las mismas 574 órdenes que NumPy. En las 115 filas reservadas acertó 107 de 115, incluidas 18 de 18 paradas. Las entradas de prueba con NaN e infinito produjeron parada. Quedan pendientes las pruebas en placa, el enlace ESP-NOW y la respuesta de los motores.
