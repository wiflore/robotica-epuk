import json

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

nb = init_notebook()

add_md(nb, """# Tutorial Interactivo de Robótica
Bienvenido a este **sandbox interactivo**. Aquí podrás cambiar parámetros (variables) en cada celda de código y ejecutarla (`Shift + Enter`) para ver matemáticamente cómo reacciona el código interno del robot. Esto conectará la teoría académica directamente con la experimentación.

Antes de empezar, ejecuta esta celda para importar las librerías necesarias:""")

add_code(nb, """import numpy as np
import matplotlib.pyplot as plt
import math

np.set_printoptions(precision=4, suppress=True)
print("¡Librerías importadas con éxito!")""")

add_md(nb, """---
## Módulo 1: Sensores y Entornos Estocásticos (Incertidumbre)

**Teoría (Norvig & Russell - Ch 26):**
> *Los robots operan en entornos que son parcialmente observables y estocásticos (impredecibles). Los sensores nunca son perfectos.*

En los simuladores académicos solemos asumir que si un obstáculo está a $10cm$, el sensor leerá exactamente `10.000`. Pero en el mundo real, los fotones infrarrojos rebotan en polvo, cambian por la luz del sol, o el sensor mismo tiene ruido eléctrico. A esto se le llama un entorno **estocástico**.

**Instrucciones:**
Cambia el valor de `nivel_de_ruido` y ejecuta la celda múltiples veces. Verás que aunque el obstáculo siga a la misma distancia, el sensor arroja números diferentes cada vez.""")

add_code(nb, """# --- MÓDULO 1: INCERTIDUMBRE SENSORIAL ---
# PARÁMETROS QUE PUEDES CAMBIAR:
# Simulamos que un obstáculo físico (como una pared) está exactamente a 10 cm.
distancia_real_obstaculo = 10.0  

# Este nivel_de_ruido define la Desviación Estándar (Sigma) de la Campana de Gauss.
# Prueba cambiándolo a 0.0 (simulador perfecto) o a 5.0 (sensor dañado/ciego).
nivel_de_ruido = 1.5             
# --------------------------------------

# 1. GENERACIÓN DE RUIDO GAUSSIANO
# Usamos np.random.normal para generar ruido eléctrico o ambiental impredecible.
# loc=0.0 significa que el ruido en promedio es cero (no está sesgado).
# scale es la magnitud del error (Desviación Estándar).
lectura_sucia = distancia_real_obstaculo + np.random.normal(loc=0.0, scale=nivel_de_ruido)

# 2. SATURACIÓN FÍSICA (CLIPPING)
# Limitamos matemáticamente los valores para imitar un sensor infrarrojo real:
# Un sensor jamás puede reportar una distancia negativa, y suele tener un límite máximo (ej: 30cm).
lectura_final = np.clip(lectura_sucia, 0.0, 30.0)

print(f"Distancia real física inmutable: {distancia_real_obstaculo} cm")
print(f"Lo que el cerebro del robot 'cree' que vió: {lectura_final:.2f} cm")""")

add_md(nb, """---
## Módulo 2: Cinemática Diferencial y Espacios Continuos (Matriz $SO(2)$)

**Teoría (Norvig & Russell - Ch 26):**
> *Los robots modelan su entorno en un espacio de estado continuo (su posición tiene coordenadas continuas) y un espacio de acción continuo.*

El movimiento de un robot con dos ruedas independientes requiere una conversión. ¿Cómo se traducen las "revoluciones de las ruedas" en un avance hacia una coordenada $(X, Y)$ específica del plano cartesiano? Usando el Grupo Espacial Ortogonal en 2D: **La Matriz $SO(2)$**.

**Instrucciones:**
Cambia la velocidad de la rueda izquierda (`vl`) y derecha (`vr`). Observa cómo el robot gira o avanza en línea recta dependendiendo de la diferencia entre ambas ruedas.""")

add_code(nb, """# --- MÓDULO 2: ESPACIO DE CONFIGURACIÓN SO(2) ---
# PARÁMETROS QUE PUEDES CAMBIAR:
vl = 0.5   # Velocidad de la rueda izquierda (-1.0 a 1.0)
vr = -0.5  # Velocidad de la rueda derecha (-1.0 a 1.0)

# Angulo actual del robot en radianes (pi/4 radianes = 45 grados)
theta_actual = np.pi/4  
# --------------------------------------

# 1. CINEMÁTICA EN EL MARCO DE REFERENCIA LOCAL (Robot)
# El robot es el centro de su propio universo.
# El avance frontal es el promedio de ambas ruedas: (vl + vr) / 2
# El giro sobre su propio eje es la diferencia: (vr - vl)
# Esto crea un vector local [X_local, Y_local, Rotación_local]
r_matrix = np.array([(vl/2)+(vr/2), 0, (vr-vl)]) 

# 2. TRANSFORMACIÓN AL MARCO DE REFERENCIA GLOBAL (Mundo)
# Para proyectar el vector local sobre el mapa cartesiano 2D, usamos
# el Grupo Espacial Ortogonal en 2D (SO(2)). Esta matriz de rotación
# gira el vector utilizando las funciones trigonométricas puras.
k_matrix = np.array([
    [ np.cos(theta_actual), -np.sin(theta_actual), 0],
    [ np.sin(theta_actual),  np.cos(theta_actual), 0],
    [ 0, 0, 1]
])

# 3. ÁLGEBRA LINEAL (Producto Punto)
# Al multiplicar la matriz global por el vector local, obtenemos
# el cambio absoluto (delta) que debe sumarse al robot en el mapa.
resultado = np.matmul(k_matrix, r_matrix)

delta_x = resultado[0]
delta_y = resultado[1]
delta_theta = resultado[2]

print("=== RESULTADOS DE LA CINEMÁTICA ===")
print(f"Desplazamiento real en X (Mundo): {delta_x:+.4f} m")
print(f"Desplazamiento real en Y (Mundo): {delta_y:+.4f} m")
print(f"Cambio de Ángulo (Rotación):      {delta_theta:+.4f} radianes")""")

add_md(nb, """---
## Módulo 3: El Perceptrón y el "Domain Shift"

**Teoría (Norvig & Russell - Ch 26):**
> *El aprendizaje robótico está limitado porque el mundo real se rehúsa a operar más rápido que el tiempo real. En simuladores se aprende rápido.*

Pero aquí hay una trampa: Si entrenas la IA en un simulador donde la distancia de los sensores es `[2, 3, 4]`, y luego la pones en el código físico donde las variables son `[200, 300, 400]`, la Inteligencia Artificial colapsará por completo. A esto se le llama **Domain Shift** (Cambio de Dominio).

Por eso, en la Capa L1 usamos un `StandardScaler` (Z-score).

**Instrucciones:**
Mira cómo los datos ruidosos de los sensores son estandarizados matemáticamente antes de entrar a la Neurona (Sigmoide) para asegurar que la media sea 0 y la desviación estándar sea 1.""")

add_code(nb, """# --- MÓDULO 3: PREPROCESAMIENTO PARA MACHINE LEARNING ---
# PARÁMETROS QUE PUEDES CAMBIAR:
# Simulamos un vector de 8 sensores en el robot físico real.
# Valores cercanos a 30 indican camino libre, valores cercanos a 0 indican pared.
# Observa que los valores en este entorno físico real rondan el número 20.
sensores_raw = np.array([20.0, 22.0, 19.5, 5.0, 4.0, 25.0, 26.0, 21.0])
# --------------------------------------

# 1. APLICACIÓN DE ESTANDARIZACIÓN (Z-SCORE)
# Calculamos la media poblacional y la desviación estándar de la lectura actual.
media = np.mean(sensores_raw)
desviacion = np.std(sensores_raw)

# Fórmula del Z-score: z = (x - mu) / sigma
# Esto destruye las unidades originales (cm) y las convierte en "Desviaciones de la Media".
# Ayuda a que la Red Neuronal ignore el "Domain Shift" entre simulador y realidad.
sensores_normalizados = (sensores_raw - media) / desviacion

print("1. Sensores Crudos (Mundo Físico Real):")
print(sensores_raw)
print(f"Media física: {media:.2f} | Desviación física: {desviacion:.2f}\\n")

print("2. Sensores Normalizados (Lo que alimenta a la Neurona):")
print(sensores_normalizados)
# Las matemáticas dictan que un array estandarizado siempre tendrá Media=0 y Desviación=1
print(f"Nueva Media: {np.mean(sensores_normalizados):.2f} | Nueva Desviación: {np.std(sensores_normalizados):.2f}\\n")

# 3. RED NEURONAL (PERCEPTIÓN)
# Definimos la función de activación Sigmoide (Comprime cualquier número infinito entre 0 y 1).
def sigmoide(x):
    return 1 / (1 + np.exp(-x))

# Array de Pesos Sinápticos ficticios aprendidos por Scikit-Learn durante el entrenamiento.
# Pesos positivos fuertes en el índice 3 y 4 detectan obstáculos hacia el lado izquierdo.
pesos = np.array([-0.5, -0.5, -0.5, 2.0, 2.0, -0.5, -0.5, -0.5])

# Producto Punto entre lo que percibe el robot y lo que aprendió la IA.
suma_ponderada = np.dot(sensores_normalizados, pesos)

# Pasamos el resultado crudo por el "Filtro" Sigmoide para obtener una probabilidad de 0 a 100%.
probabilidad_pared = sigmoide(suma_ponderada)

print(f"3. Predicción del Modelo ML:")
print(f"Probabilidad matemática de que haya una pared a la izquierda: {probabilidad_pared*100:.1f}%")""")

add_md(nb, """---
## Módulo 4: Arquitectura de Subsunción (El Árbitro)

**Teoría:**
Los robots tienen múltiples prioridades conflictivas (Ej: Tarea A = Buscar la puerta; Tarea B = ¡No chocar con la pared!). La arquitectura de subsunción no mezcla las prioridades; en su lugar, organiza los "instintos" de forma piramidal. Si un instinto superior (supervivencia) se asusta, silencia por completo al instinto inferior.

**Instrucciones:**
Juega con las tres variables del estado del mundo. Observa la salida del código para entender exactamente por qué el árbitro (`update()`) elige una u otra capa. Si `densidad_trampa` sube de 200, **siempre** ganará L3, sin importar las demás variables.""")

add_code(nb, """# --- MÓDULO 4: MODELO DE SUBSUNCIÓN (PRIORIDADES ESTRICTAS) ---
# EL ESTADO DEL MUNDO (¡Cámbialos y ejecuta para ver qué capa toma el control!):
densidad_trampa = 50           # Métrica de mapa: Si pasa de 200, el robot asume que está atascado en un laberinto en U.
distancia_frente = 15.0        # Sensor Frontal: Si es menor a 11.0 cm, hay colisión inminente de frente.
probabilidad_pared_IA = 0.80   # Predicción ML: Si la red neuronal escupe > 0.60, asume que debe bordear una pared.
# ------------------------------------------

# Funciones de Respuesta que imitan los módulos de comportamiento autónomo
def L3_Escape(): return "CAPA L3 (Prioridad Absoluta): ¡Estoy Atascado! Activando giro ciego heurístico."
def L2_Evasion(): return "CAPA L2 (Prioridad Alta): ¡Cuidado! Evadiendo obstáculo frontal detectado por IR."
def L1_IA(): return "CAPA L1 (Prioridad Media): Bordeando pared usando el Perceptrón (Machine Learning)."
def L0_Meta(): return "CAPA L0 (Base): Camino Despejado. Aplicando Control Proporcional P para ir a la meta."

# Función Árbitro: Implementación clásica del Paper de Subsumption Architecture (1986).
# A diferencia de lógica borrosa (Fuzzy Logic), aquí las capas NO negocian ni promedian velocidades.
# La capa jerárquicamente superior silencia de tajo a la inferior mediante la secuencia de 'if/return'.
def arbitro_subsuncion():
    print("=== PROCESAMIENTO DEL ÁRBITRO DE SUBSUNCIÓN ===")
    
    # 1. Supervivencia de Máximo Nivel: Escapar de bucles infinitos (Trampas locales)
    if densidad_trampa > 200:
        return L3_Escape()
        
    # 2. Supervivencia a Colisiones Frontales (Reactiva)
    if distancia_frente < 11.0:
        return L2_Evasion()
        
    # 3. Comportamiento Guiado por Percepción Estructurada (IA / Seguimiento de pared)
    if probabilidad_pared_IA > 0.60:
        return L1_IA()
        
    # 4. Comportamiento Predeterminado (Drive to Goal)
    return L0_Meta()

resultado_final = arbitro_subsuncion()
print("\\nACCIÓN SELECCIONADA DEFINITIVA ->", resultado_final)
print("(Las capas inferiores a la seleccionada ni siquiera son evaluadas / son silenciadas)")""")

with open("/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Tutorial_Interactivo_Robotica.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print("Tutorial_Interactivo_Robotica.ipynb generated successfully!")
