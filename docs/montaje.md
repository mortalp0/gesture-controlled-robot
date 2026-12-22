# Montaje del prototipo de 2025

Para explicar cómo armé el carrito recuperé las fotos del reporte que entregué en Dispositivos Programables. Si quieres seguir el montaje, ten a la mano el [diagrama de conexiones](../hardware/wiring.pdf) y empieza por ubicar los dos motorreductores. El [firmware actual](../firmware/) permite observar las órdenes por el monitor serie con los motores desactivados.

## 1. Chasis y electrónica

| Piezas del vehículo | Prueba en protoboard |
|:---:|:---:|
| ![Placa del chasis, dos ruedas y motorreductores amarillos](img/kit.png) | ![Placa de desarrollo y conexiones de prueba en protoboard](img/protoboard.png) |

A la izquierda dejé las piezas antes de armar el chasis. Cada uno de los dos motorreductores amarillos mueve una rueda. Esto me permitió controlar cada lado del carrito por separado. A la derecha puedes ver cómo hice las conexiones de prueba en la protoboard.

## 2. Distribución de los componentes

![Vista superior del vehículo con la electrónica y el cableado sobre el chasis](img/cableado.png)

Para leer el diagrama junto con esta foto, empieza en una rueda y sigue los dos cables de su motor hasta el controlador L298N. Luego haz lo mismo con la otra. Así puedes distinguir las conexiones de los motores de los cables que llevan las señales del ESP32. En la [vista lateral](../README.md) puedes ver cuánto espacio quedó sobre el chasis.

## 3. Alimentación en el montaje final

![Batería externa sujeta sobre el vehículo con bandas elásticas](img/bateria.png)

Al final sujeté la batería externa sobre el chasis con bandas elásticas. Para reproducir las [pruebas de diagnóstico](laboratorio.md#placas-y-diagnóstico), mantén desconectada la alimentación de los motores.

Las cinco fotografías proceden del informe *Control de un robot móvil mediante gestos de la mano* (abril de 2025). Los [resultados del clasificador por centroides](../README.md#clasificación-en-el-esp32) se obtuvieron después, con datos guardados. Queda pendiente validar ese clasificador en el vehículo.
