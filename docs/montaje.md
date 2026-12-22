# Montaje del prototipo de 2025

El proyecto de Dispositivos Programables combinó un sensor en la mano con un vehículo de dos ruedas motrices. Estas fotos documentan la construcción original. El [firmware actual](../firmware/) permite observar las órdenes por el monitor serie con los motores desactivados.

## 1. Chasis y electrónica

| Piezas del vehículo | Prueba en protoboard |
|:---:|:---:|
| ![Placa del chasis, dos ruedas y motorreductores amarillos](img/kit.png) | ![Placa de desarrollo y conexiones de prueba en protoboard](img/protoboard.png) |

La foto de la izquierda muestra las piezas antes de ensamblar el chasis. A la derecha se aprecia el montaje de prueba. Para identificar las conexiones, consulta el [esquema eléctrico](../hardware/wiring.pdf).

## 2. Distribución de los componentes

![Vista superior del vehículo con la electrónica y el cableado sobre el chasis](img/cableado.png)

La vista superior permite seguir el recorrido de los cables entre los motores y la electrónica. En la [vista lateral del README](../README.md) se aprecia la altura del conjunto.

## 3. Alimentación en el montaje final

![Batería externa sujeta sobre el vehículo con bandas elásticas](img/bateria.png)

La batería externa quedó sujeta sobre el chasis. Para reproducir las [pruebas de diagnóstico](laboratorio.md#placas-y-diagnóstico), mantén desconectada la alimentación de los motores.

Las cinco fotografías proceden del informe *Control de un robot móvil mediante gestos de la mano* (abril de 2025). Los [resultados del clasificador por centroides](../README.md#clasificación-en-el-esp32) se obtuvieron después, con datos guardados. Queda pendiente validar ese clasificador en el vehículo.
