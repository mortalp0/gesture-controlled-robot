import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.utils import to_categorical

from arduinoKeras import weights
from arduinoKeras import layers
from arduinoKeras import scaling

import matplotlib.pyplot as plt

# Importar datos
num_classes = 5
from pathlib import Path
data = Path(__file__).resolve().parents[1] / 'data'
P = np.load(data / 'P.npy')
T = np.load(data / 'T.npy').ravel().astype(int)

# Preprocesamiento de datos
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

tf.keras.utils.set_random_seed(42)
X, X_test, y, y_test = train_test_split(P, T, test_size=0.2, stratify=T, random_state=42)
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.1, stratify=y, random_state=42)
scaler = StandardScaler().fit(X_train)
P_train, P_val, P_test = map(scaler.transform, (X_train, X_val, X_test))
T_train, T_val, T_test = (to_categorical(a, num_classes) for a in (y_train, y_val, y_test))

# Establecer hiperparametros de algoritmo (tasa aprendizaje, epocas)
epochs = 1000

# Definir la aquitectura de la red neuronal
hiddenNodes = 2
inputs = 3

model = Sequential()
model.add(Dense(hiddenNodes, activation = 'relu', input_dim=inputs))
model.add(Dense(num_classes, activation = 'softmax'))
model.summary()

# Declarar Funcion de perdida
loss = 'categorical_crossentropy'

# Optimizador
optimizer = tf.keras.optimizers.Adam()


# Entrenamiento
model.compile(loss = loss,
              optimizer = optimizer,
              metrics = ["accuracy"])

history = model.fit(P_train, T_train, epochs = epochs, verbose = 1, validation_data=(P_val, T_val))
plt.xlabel('Epocas')
plt.ylabel('Perdida')
plt.plot(history.epoch, np.array(history.history['loss']),'b', label='Perdida de entrenamiento')
plt.plot(history.epoch, np.array(history.history['val_loss']),'r', label='Perdida de validacion')
plt.grid()
plt.legend()

plt.figure()
plt.plot(history.history['accuracy'])
plt.plot(history.history['val_accuracy'])
plt.legend(['Exactitud de entrenamiento','Exactitud de validacion'])
plt.grid()

print(f"Exactitud de prueba: {model.evaluate(P_test, T_test)[1]}")


# Extraer el modelo neuronal para Arduino
weights(model.layers,3) # Pesos y bias
scaling(scaler,3) # Media y la desviacion estandar
layers(model.layers) # Arquitectura de la red neuronal

plt.show()
