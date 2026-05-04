import os
import json

# Directorio de salida
OUTPUT_DIR = "Tutoriales_Avanzados"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# --- UTILIDADES JUPYTER ---
def init_notebook():
    return {
        "cells": [],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

def add_md(notebook, text):
    lines = text.split('\n')
    source = [line + "\n" for line in lines[:-1]]
    if lines:
        source.append(lines[-1])
    notebook["cells"].append({
        "cell_type": "markdown",
        "metadata": {},
        "source": source
    })

def add_code(notebook, text):
    lines = text.split('\n')
    source = [line + "\n" for line in lines[:-1]]
    if lines:
        source.append(lines[-1])
    notebook["cells"].append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source
    })

def save_nb(notebook, filename):
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1, ensure_ascii=False)
    print(f"Generado: {filepath}")

# =====================================================================
# 1. PERCEPCIÓN Y LOCALIZACIÓN (FILTROS DE KALMAN Y PARTÍCULAS)
# =====================================================================
nb1 = init_notebook()
add_md(nb1, """# Módulo 1: Percepción y Localización Robótica
*(Basado en el Capítulo 26.4 de Russell & Norvig)*

La percepción robótica consiste en estimar cantidades relevantes para tomar decisiones a partir de datos de sensores. Debido a que el mundo es **parcialmente observable**, los robots mantienen un "Belief State" (Estado de Creencia), típicamente modelado con probabilidad.

## 1.1 Filtro de Kalman (Predicción + Actualización)
El Filtro de Kalman asume que la posición del robot es una Campana de Gauss (una media $\mu$ y una incertidumbre $\sigma^2$).
""")
add_code(nb1, """import numpy as np
import matplotlib.pyplot as plt

# --- MOCK DATA: FILTRO DE KALMAN 1D ---
# Creencia inicial del robot: "Creo que estoy en X=10, pero mi incertidumbre (Varianza) es alta (4.0)"
mu_creencia = 10.0
var_creencia = 4.0

# Medición del GPS/Sensor: "El sensor dice que estás en X=12, con varianza 2.0 (más preciso)"
mu_sensor = 12.0
var_sensor = 2.0

# --- MATEMÁTICA DEL FILTRO DE KALMAN (Update Step) ---
# Multiplicación de dos Gaussianas: La nueva creencia es una mezcla ponderada por la certeza.
# Fórmula: mu_nueva = (mu1*var2 + mu2*var1) / (var1 + var2)
nueva_mu = (mu_creencia * var_sensor + mu_sensor * var_creencia) / (var_creencia + var_sensor)

# Fórmula: 1/var_nueva = 1/var1 + 1/var2
nueva_var = 1.0 / ( (1.0/var_creencia) + (1.0/var_sensor) )

print("=== ACTUALIZACIÓN DE KALMAN ===")
print(f"Creencia Anterior: X = {mu_creencia:.2f} (Incertidumbre: {var_creencia:.2f})")
print(f"Medición Sensor:   X = {mu_sensor:.2f} (Incertidumbre: {var_sensor:.2f})")
print(f"Nueva Creencia:    X = {nueva_mu:.2f} (Incertidumbre Reducida: {nueva_var:.2f})")
# El robot confía más en el sensor porque su varianza es menor (2.0 vs 4.0).
""")

add_md(nb1, """## 1.2 Localización de Monte Carlo (MCL / Filtro de Partículas)
Para entornos no-lineales donde Kalman falla, el robot usa cientos de "partículas" (hipótesis). Si una partícula cae dentro de una pared según el mapa, el robot "mata" esa partícula.""")
add_code(nb1, """# --- MOCK DATA: FILTRO DE PARTÍCULAS ---
num_particulas = 5

# Partículas: Hipótesis de dónde podría estar el robot en el eje X
particulas_x = np.array([2.0, 5.0, 10.0, 15.0, 20.0])

# El robot lee su sensor: "Tengo una pared exactamente a 5 metros a mi izquierda"
# Sabemos por el mapa real que hay una pared en X=0 y otra en X=10.
# Por tanto, las únicas posiciones lógicas posibles son X=5 y X=15.

print("Pesos iniciales de las partículas:")
pesos = np.ones(num_particulas) / num_particulas
print(pesos)

# --- ACTUALIZACIÓN DE PESOS (IMPORTANCE SAMPLING) ---
# Penalizamos las partículas que contradicen la lectura del sensor.
for i in range(num_particulas):
    # Si la partícula asume X=10, el sensor diría que la pared de X=0 está a 10m de distancia.
    # Pero el robot físico midió 5m. ¡Contradicción!
    distancia_a_pared_desde_particula = particulas_x[i] - 0 
    
    # Comparamos la lectura simulada con la lectura real usando un error absoluto
    error = abs(distancia_a_pared_desde_particula - 5.0)
    
    # Asignamos un peso: A menor error, mayor probabilidad de supervivencia
    pesos[i] = np.exp(-error)

# Normalizamos para que sumen 1 (100% de probabilidad)
pesos_normalizados = pesos / np.sum(pesos)

print("\\nPesos tras leer el sensor (Observa quién sobrevive):")
for p_x, p_peso in zip(particulas_x, pesos_normalizados):
    print(f"Hipótesis X={p_x:04.1f} -> Probabilidad de ser la posición real: {p_peso*100:.1f}%")
""")
save_nb(nb1, "NB1_Percepcion_Localizacion.ipynb")


# =====================================================================
# 2. PLANEAMIENTO DE MOVIMIENTO (C-SPACE y RRT)
# =====================================================================
nb2 = init_notebook()
add_md(nb2, """# Módulo 2: Planeamiento de Movimiento (Motion Planning)
*(Basado en el Capítulo 26.5 de Russell & Norvig)*

## 2.1 Espacio de Configuración (C-Space) y Suma de Minkowski
Los algoritmos no planifican para un robot con forma compleja. Transforman el problema encogiendo al robot a un solo "punto" matemático, e "inflando" los obstáculos físicos por el radio del robot. Esto garantiza que si el punto no toca el obstáculo inflado, el robot físico tampoco chocará.
""")
add_code(nb2, """# --- MOCK DATA: ESPACIO DE CONFIGURACIÓN ---
radio_del_robot = 3.0

# El obstáculo en el mundo real (Workspace) es un cuadrado desde X=10 hasta X=20
obstaculo_real_min_x = 10.0
obstaculo_real_max_x = 20.0

# --- INFLANDO EL OBSTÁCULO (Minkowski Sum Falsa 1D) ---
# Expandimos el peligro por el radio del robot en ambas direcciones.
c_space_min_x = obstaculo_real_min_x - radio_del_robot
c_space_max_x = obstaculo_real_max_x + radio_del_robot

print("=== ESPACIO DE CONFIGURACIÓN (C-SPACE) ===")
print(f"Obstáculo Físico Real: Ocupa desde X={obstaculo_real_min_x} hasta X={obstaculo_real_max_x}")
print(f"Obstáculo Inflado (C-Space): Ocupa desde X={c_space_min_x} hasta X={c_space_max_x}")

# Verificamos una colisión matemática:
posicion_centro_robot = 8.0 
print(f"\\nSi el centro del robot está en X={posicion_centro_robot}:")

# Para la computadora, el robot es solo el punto X=8.0.
if c_space_min_x < posicion_centro_robot < c_space_max_x:
    print("-> ¡El planificador de rutas lo rechaza! (Colisión en C-Space detectada)")
else:
    print("-> ¡Movimiento válido! (El punto matemático está libre)")
""")

add_md(nb2, """## 2.2 RRT (Rapidly-exploring Random Trees)
Debido a que el plano 2D es infinito, no podemos evaluarlo todo. Los RRTs toman un plano continuo y lanzan puntos aleatorios, conectándolos al árbol para explorar laberintos rápidamente.""")
add_code(nb2, """import numpy as np

# --- MOCK DATA: GENERACIÓN RRT ---
nodo_inicio = np.array([0, 0])
nodo_meta = np.array([100, 100])
arbol_rrt = [nodo_inicio]

print("Generando el árbol RRT...")

# Simulamos 3 iteraciones de expansión aleatoria
for iteracion in range(3):
    # 1. Muestrear un punto aleatorio en el C-Space
    punto_aleatorio = np.random.uniform(0, 100, size=2)
    
    # 2. Encontrar el nodo más cercano en nuestro árbol existente
    # (Para simplificar, asumimos que siempre es el último nodo agregado)
    nodo_mas_cercano = arbol_rrt[-1]
    
    # 3. Dar un 'paso' desde el nodo más cercano hacia el punto aleatorio
    vector_direccion = punto_aleatorio - nodo_mas_cercano
    distancia = np.linalg.norm(vector_direccion)
    
    # Normalizamos el vector y damos un paso de longitud máxima 10.0
    if distancia > 0:
        paso_maximo = 10.0
        nuevo_nodo = nodo_mas_cercano + (vector_direccion / distancia) * paso_maximo
        
        # 4. Asumiendo que no hay colisión, agregamos el nuevo nodo al árbol
        arbol_rrt.append(nuevo_nodo)
        print(f"Iteración {iteracion+1}: Nodo expandido hacia [X:{nuevo_nodo[0]:.1f}, Y:{nuevo_nodo[1]:.1f}]")

print(f"Total de nodos en el árbol: {len(arbol_rrt)}")
""")
save_nb(nb2, "NB2_Planeamiento_Movimiento.ipynb")


# =====================================================================
# 3. CONTROL DE TRAYECTORIA Y PID
# =====================================================================
nb3 = init_notebook()
add_md(nb3, """# Módulo 3: Control de Trayectoria y Optimización
*(Basado en el Capítulo 26.5 de Russell & Norvig)*

Una vez que el Planeador (RRT) te da una ruta matemática, el robot físico debe ejecutarla. Debido a la inercia (momentum) y la fricción, aplicar control proporcional puro ($P$) a menudo hace que el robot tiemble o sobrepase la meta (Overshoot). 

## 3.1 Controlador PID (Proporcional, Integral, Derivativo)
Un controlador PID soluciona el "Overshoot" reduciendo la velocidad anticipadamente a medida que se acerca a la meta (Derivativo), y corrigiendo si el robot se queda estancado justo antes de llegar (Integral).
""")
add_code(nb3, """# --- MOCK DATA: CONTROLADOR PID EN 1D ---
# Posición a la que queremos llegar
meta = 100.0
posicion_robot = 0.0

# Ganancias del PID (¡Cámbialas!)
Kp = 0.1   # Proporcional: Fuerza base hacia la meta.
Ki = 0.0   # Integral: Ayuda si el robot se queda corto por fricción.
Kd = 0.2   # Derivativo: Frena al robot para evitar que se pase de la meta.

error_previo = 0.0
integral = 0.0

print("=== LAZO DE CONTROL PID ===")
# Simulamos 10 pasos de tiempo
for t in range(10):
    # 1. Calcular el error actual
    error = meta - posicion_robot
    
    # 2. Término Proporcional (P)
    P = Kp * error
    
    # 3. Término Integral (I): Suma de errores pasados
    integral += error
    I = Ki * integral
    
    # 4. Término Derivativo (D): Tasa de cambio del error (Freno)
    derivada = error - error_previo
    D = Kd * derivada
    
    # 5. Señal de Control Total enviada a los motores (Fuerza)
    fuerza_motor = P + I + D
    
    # 6. Actualizar el mundo físico (El robot se mueve)
    # Simulamos inercia permitiendo un gran salto
    posicion_robot += fuerza_motor * 2.0 
    error_previo = error
    
    print(f"Tiempo {t}: Posición = {posicion_robot:05.1f} | Error = {error:04.1f} | Fuerza aplicada = {fuerza_motor:.1f}")
""")

add_md(nb3, """## 3.2 LQR (Linear Quadratic Regulator)
Mientras el PID se sintoniza manualmente, LQR es una técnica de **Control Óptimo**. Define matemáticamente qué es más "caro": usar mucha energía en el motor o tardar mucho tiempo en llegar a la meta. LQR minimiza una función de costo cuadrática para calcular el esfuerzo perfecto automáticamente.
""")
save_nb(nb3, "NB3_Control_de_Trayectoria.ipynb")


# =====================================================================
# 4. APRENDIZAJE POR REFUERZO Y HUMANOS
# =====================================================================
nb4 = init_notebook()
add_md(nb4, """# Módulo 4: Reinforcement Learning y Humanos
*(Basado en los Capítulos 26.7 y 26.8 de Russell & Norvig)*

Entrenar un robot en el mundo físico es extremadamente lento y peligroso (¡el robot se rompe!). La estrategia moderna es entrenar en simuladores y luego transferir la "Inteligencia Artificial" a la realidad (**Sim-to-Real**).

## 4.1 Domain Randomization (Aleatorización de Dominio)
Si el robot se aprende un simulador de memoria, fracasará en el mundo real. La solución es inyectar un ruido físico extremo en la simulación durante el entrenamiento, para que la red neuronal sea "Robusta".
""")
add_code(nb4, """import numpy as np

# --- MOCK DATA: SIM-TO-REAL ---
print("Entrenando política en el Simulador (Con Domain Randomization)...")

# Simulamos 5 episodios de entrenamiento donde el motor y la fricción del piso cambian mágicamente
for episodio in range(5):
    friccion_piso_simulada = np.random.uniform(0.1, 0.9)
    peso_robot_simulado = np.random.uniform(1.0, 3.0)
    
    print(f"Episodio {episodio+1}: Entrenando con Fricción={friccion_piso_simulada:.2f}, Peso={peso_robot_simulado:.2f}kg")

print("\\n-> La IA resultante aprendió a no depender de una fricción perfecta.")
print("-> ¡Despliegue exitoso en el mundo real (Zero-Shot Transfer)!")
""")

add_md(nb4, """## 4.2 Clonación de Comportamiento (Imitation Learning)
En vez de diseñar una función de recompensa (Reward Function), el humano maneja el robot mediante un control remoto (Kinesthetic Teaching). El robot recopila un Dataset de `(Estado -> Acción)` y usa Aprendizaje Supervisado para imitar la política.
""")
add_code(nb4, """import numpy as np
from sklearn.neighbors import KNeighborsClassifier

# --- MOCK DATA: IMITATION LEARNING ---
# Dataset de Demostraciones Humanas:
# X (Estado): [Lectura_Sensor_Izquierdo, Lectura_Sensor_Derecho]
estados_humanos = np.array([
    [30.0, 30.0],  # Camino despejado
    [5.0,  30.0],  # Pared cerca a la izquierda
    [30.0, 5.0],   # Pared cerca a la derecha
])

# Y (Acciones del Humano con Joystick):
# 0 = Avanzar Recto, 1 = Girar Derecha, 2 = Girar Izquierda
acciones_humanas = np.array([0, 1, 2])

print("Entrenando el modelo K-NN para imitar al humano...")
modelo_imitacion = KNeighborsClassifier(n_neighbors=1)
modelo_imitacion.fit(estados_humanos, acciones_humanas)

# Prueba del modelo clonado en el mundo real
estado_nuevo_robot = np.array([[4.0, 29.0]]) # ¡Pared muy cerca a la izquierda!
accion_predicha = modelo_imitacion.predict(estado_nuevo_robot)

acciones_dict = {0: "Avanzar Recto", 1: "Girar Derecha", 2: "Girar Izquierda"}
print(f"\\nEstado nuevo: {estado_nuevo_robot[0]}")
print(f"La Inteligencia Artificial decide: {acciones_dict[accion_predicha[0]]}")
""")
save_nb(nb4, "NB4_Aprendizaje_e_Interaccion.ipynb")
