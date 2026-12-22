# Robot móvil controlado por gestos

**Autor · Manuel Eduardo Pabón Rodrigo**

Desarrollé este robot como proyecto final de la asignatura **Dispositivos Programables** durante la carrera de **Ingeniería Biomédica**.

Un guante con acelerómetro MPU6050 mide la orientación de la mano. Un ESP32 clasifica cada lectura en una de cinco órdenes y la transmite por ESP-NOW a un segundo ESP32. Este repositorio permite estudiar las decisiones del clasificador sin montar el robot.

> **Solo diagnóstico.** El clasificador por centroides aún requiere validación física. Mantén desconectada la alimentación de los motores. El receptor viene con la salida de motores desactivada.

![Vista lateral del robot con el chasis, las ruedas y la electrónica de control](docs/img/robot.png)

*Prototipo universitario de abril de 2025 · [Ver el montaje paso a paso](docs/montaje.md)*

## Del gesto a la orden

```mermaid
flowchart LR
  A[MPU6050] -->|X, Y, Z| B[ESP32 · Centroides]
  B -->|ESP-NOW| C[ESP32 · Receptor]
  C --> D[Monitor serie]
  C -. Desactivado .-> E[L298N · Motores]
```

## Clasificación en el ESP32

El [emisor](firmware/transmitter/transmitter.ino) normaliza los tres ejes y elige el centroide más cercano por distancia euclídea al cuadrado. Los parámetros se calculan fuera de la placa. Cada 200 ms envía una orden de 1 a 5. Si falla la lectura o un eje no es finito, envía la orden 5 (parada).

El clasificador acertó **107 de 115 gestos (93,04 %)** en la partición de prueba, incluidas las 18 paradas. De los ocho errores, seis produjeron paradas y dos confundieron izquierda con avance.

[Compilar los cuatro programas con PlatformIO](docs/laboratorio.md#compilación).

## Reproducir el experimento

Desde la raíz del repositorio, con Python 3.12 en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python verify.py
python baseline.py
python -m unittest -v
```

En Linux o macOS activa el entorno con `source .venv/bin/activate`. Para estas pruebas basta NumPy.

## Comparación con la red histórica

[verify.py](verify.py) lee los parámetros directamente del [modelo histórico](firmware/transmitter/model.h), comprueba los archivos de datos y reproduce la inferencia en Python. Las filas indican el gesto registrado y las columnas la orden predicha.

| Gesto real | Avance | Retroceso | Derecha | Izquierda | Parada |
|---|---:|---:|---:|---:|---:|
| Avance | 139 | 0 | 0 | 0 | 0 |
| Retroceso | 4 | 86 | 0 | 22 | 10 |
| Derecha | 0 | 0 | 104 | 0 | 34 |
| Izquierda | 33 | 0 | 0 | 52 | 0 |
| Parada | **87** | 0 | 0 | 0 | 3 |

Se reprodujeron **384 coincidencias en 574 muestras (66,90 %)**. La media y la desviación del firmware difieren de las del conjunto disponible. Se desconoce qué muestras se usaron para obtener esos pesos.

### Evaluación sobre las mismas 115 filas

[baseline.py](baseline.py) reserva un total de 115 muestras mediante una división estratificada por clase con semilla 42. Con las otras 459 calcula la normalización y el centro de cada clase. Asigna cada lectura al centro más cercano por distancia euclídea.

| Método | Aciertos en las mismas 115 filas | Paradas reconocidas |
|---|---:|---:|
| Red histórica | 73/115 | 0/18 |
| Centroide más cercano | 107/115 | 18/18 |

La comparación es exploratoria. Puede haber lecturas consecutivas de una misma sesión en ambas particiones. La red histórica se conserva para comparación y no se incluye en el binario del emisor. Para evaluar generalización hacen falta sesiones independientes, distintos usuarios y pruebas de transiciones entre gestos.

## Explorar el proyecto

- [Guía del laboratorio](docs/laboratorio.md) — placas, captura y entrenamiento opcional.
- [Datos](data/) — cinco grupos de aceleraciones y sus matrices consolidadas.
- [Firmware](firmware/) — lectura de dirección, captura, emisor y receptor.
- [Diagrama de conexiones](hardware/wiring.pdf) y [cuatro piezas STL](hardware/stl/).
- [Créditos y procedencia](CREDITS.md) — autoría y cambios de esta edición.
