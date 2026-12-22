# Robot móvil controlado por gestos

**Autor · Manuel Eduardo Pabón Rodrigo**

Para mi proyecto final de **Dispositivos Programables**, en Ingeniería Biomédica, armé un carrito de dos ruedas y un guante para manejarlo con la mano. Quería darle cinco indicaciones con el guante. Podía pedirle que avanzara, que retrocediera, que girara a la derecha o a la izquierda y, sobre todo, que se detuviera.

En el guante coloqué un MPU6050 y un ESP32. En el carrito usé otro ESP32 para recibir las órdenes por ESP-NOW. Para seguir lo que pasa entre el movimiento de la mano y el giro de las ruedas, dejé una forma de probar la clasificación en la computadora con las lecturas que guardé durante el proyecto.

> **Solo diagnóstico.** El clasificador por centroides aún requiere validación física. Mantén desconectada la alimentación de los motores. El receptor viene con la salida de motores desactivada.

![Vista lateral del robot con el chasis, las ruedas y la electrónica de control](docs/img/robot.png)

*Prototipo universitario de abril de 2025 · [Ver el montaje paso a paso](docs/montaje.md)*

## Del gesto a la orden

Si inclinas la mano y la dejas quieta, el acelerómetro sigue dando lecturas. La gravedad se reparte entre los tres ejes según cómo esté orientado el sensor. Esa es la pista que usé para distinguir una posición de la mano de otra.

El primer ESP32 toma los tres valores y decide qué número mandar. Por ejemplo, si reconoce un giro a la izquierda, envía un **4**. En el monitor serie del segundo ESP32 deberías ver ese mismo **4**.

```mermaid
flowchart LR
  A[MPU6050] -->|X, Y, Z| B[ESP32 · Centroides]
  B -->|ESP-NOW| C[ESP32 · Receptor]
  C --> D[Monitor serie]
  C -. Desactivado .-> E[L298N · Motores]
```

## Clasificación en el ESP32

Para esta versión calculé en la computadora una posición representativa de cada gesto. Primero puse las lecturas de los tres ejes en una escala común y luego saqué el promedio de X, Y y Z para cada grupo. A ese punto promedio se le llama **centroide**.

El [emisor](firmware/transmitter/transmitter.ino) normaliza cada lectura con los mismos parámetros y la compara con los cinco centroides. Se queda con el más cercano. Usé la distancia al cuadrado porque sacar la raíz de las cinco distancias daría el mismo ganador.

Aproximadamente cada 200 ms el emisor manda una orden del 1 al 5. Si falla la lectura o algún eje tiene un valor no finito, manda un **5**, que corresponde a detenerse.

Al probarlo con datos guardados acertó **107 de 115 veces (93,04 %)**. Para entender los ocho errores, revisé qué habría recibido el carrito. Cuatro veces habría parado en lugar de retroceder. De los giros a la izquierda, dos se confundieron con parada y otros dos con avance.

[Compilar los cuatro programas con PlatformIO](docs/laboratorio.md#compilación).

## Reproducir el experimento

Puedes empezar sin el guante ni el carrito. Abre PowerShell en la carpeta del proyecto y usa Python 3.12. Los primeros tres comandos preparan el entorno. Con `verify.py` puedes revisar la red neuronal original y con `baseline.py` comparar los dos métodos. El último comando ejecuta las pruebas automáticas.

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

De las 574 lecturas, la red acertó **384 (66,90 %)**. La fila que más me interesa es la última. De las 90 veces que el gesto indicaba detenerse, en 87 la red habría mandado avanzar. Por eso dejé las salidas de los motores desactivadas para estas pruebas.

Al revisar los parámetros encontré que la media y la desviación guardadas en el firmware difieren de las que obtengo con los datos disponibles. No tengo el registro de qué muestras se usaron para calcular los pesos originales.

### Evaluación sobre las mismas 115 filas

[baseline.py](baseline.py) reserva un total de 115 muestras mediante una división estratificada por clase con semilla 42. Con las otras 459 calcula la normalización y el centro de cada clase. Asigna cada lectura al centro más cercano por distancia euclídea.

| Método | Aciertos en las mismas 115 filas | Paradas reconocidas |
|---|---:|---:|
| Red histórica | 73/115 | 0/18 |
| Centroide más cercano | 107/115 | 18/18 |

Aquí volví a fijarme en las paradas. Esta vez son 18 porque solo estoy contando las que quedaron en el grupo de prueba. El clasificador por centroides reconoció las 18, pero dos lecturas tomadas una detrás de otra pueden parecerse mucho y quedar una en entrenamiento y otra en prueba. Me queda comprobar qué pasa cuando otra persona se pone el guante o cuando lo vuelvo a colocar en otra sesión.

La red histórica se conserva para comparación y no se incluye en el binario del emisor. También queda por probar qué orden se genera mientras la mano pasa de un gesto a otro.

## Explorar el proyecto

- [Guía del laboratorio](docs/laboratorio.md) — placas, captura y entrenamiento opcional.
- [Datos](data/) — cinco grupos de aceleraciones y sus matrices consolidadas.
- [Firmware](firmware/) — lectura de dirección, captura, emisor y receptor.
- [Diagrama de conexiones](hardware/wiring.pdf) y [cuatro piezas STL](hardware/stl/).
- [Créditos y procedencia](CREDITS.md) — autoría y cambios de esta edición.
