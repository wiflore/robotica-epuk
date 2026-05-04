import json
import re

# Cargar el notebook original del entregable
with open('/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Entrega_Pry_Parte1.ipynb', 'r') as f:
    original = json.load(f)

# Extraer el código fuente de las celdas clave
sim_code_source = original['cells'][3]['source']
ctrl_code_source = original['cells'][5]['source']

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

def add_code(notebook, source):
    # Si source es un string, lo convertimos a lista de lineas con salto
    if isinstance(source, str):
        lines = source.split('\n')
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

add_md(nb, """# Tutorial Interactivo 2: Pruebas Unitarias del Código Real
A diferencia del primer tutorial que usaba funciones simplificadas, este notebook importa las **clases exactas de tu proyecto** (`Robot_c`, `ProxSensor_c`, `Controller_c`). 

El objetivo es instanciarlas con "Mock Data" (Datos de prueba) para ver en tiempo real cómo tu código evalúa la cinemática, el raycasting y la subsunción.

### Paso 1: Importar el Simulador Base
La siguiente celda oculta contiene todo el código real de tu entregable para la simulación física.""")

# Inyectar el código del simulador
add_code(nb, sim_code_source)

add_md(nb, """---
### Módulo 1: Cinemática Directa del Robot (`Robot_c`)
Vamos a crear una instancia de tu robot real y probar el método `updatePosition`. Observa cómo la matriz de rotación del código actualiza las coordenadas reales del objeto.
**Instrucciones:** Cambia `vl` y `vr` y ejecuta la celda repetidamente.""")

add_code(nb, """# --- MÓDULO 1: PRUEBA DE CINEMÁTICA ---
# Instanciamos la clase central del simulador de la Entrega 1.
# x_prop, y_prop: Coordenadas iniciales en el plano cartesiano (0,0 es el centro).
# heading: Dirección hacia la que mira el robot inicialmente (0 rad = Derecha).
mi_robot = Robot_c(x_prop=0, y_prop=0, heading=0)

# Parámetros de velocidad que puedes cambiar (Rango válido: -1.0 a 1.0):
vl = 1.0   # Velocidad de la rueda izquierda
vr = -1.0  # Velocidad de la rueda derecha (Signos opuestos = giro sobre el propio eje)

print("POSICIÓN INICIAL ANTES DEL FRAME:")
print(f"X: {mi_robot.x:.2f}, Y: {mi_robot.y:.2f}, Theta (rads): {mi_robot.theta:.2f}")

# Llamamos a updatePosition() que internamente:
# 1. Convierte (vl, vr) a un vector de avance y giro local.
# 2. Aplica la multiplicación por la matriz de rotación SO(2).
# 3. Actualiza las coordenadas globales del robot.
mi_robot.updatePosition(vl, vr)

print("\\nPOSICIÓN DESPUÉS DE 1 FRAME DE SIMULACIÓN:")
print(f"X: {mi_robot.x:.2f}, Y: {mi_robot.y:.2f}, Theta (rads): {mi_robot.theta:.2f}")
""")

add_md(nb, """---
### Módulo 2: Raycasting Trigonométrico (`ProxSensor_c` y `Obstacle_c`)
El sensor de tu robot usa `atan2(sin, cos)` para determinar si choca con un círculo. Creemos un obstáculo falso (Mock Obstacle) y veamos si el sensor real lo detecta.""")

add_code(nb, """# --- MÓDULO 2: PRUEBA DE RAYCASTING TRIGONOMÉTRICO ---
# El robot sigue estando en (0,0) mirando hacia 0 radianes (hacia el eje X positivo).
# Creamos un sensor infrarrojo acoplado al robot.
# disp=0: Desplazamiento angular del sensor relativo al frente del robot (Apunta recto).
mi_sensor = ProxSensor_c(mi_robot, disp=0)

# Creamos un objeto de la clase Obstacle_c simulado.
# Lo ubicamos en x=15, y=0. Su tamaño será de radio=5.
obstaculo_mock = Obstacle_c(x_prop=15, y_prop=0, radius=5)

# Forzamos la lectura inicial del sensor a su valor máximo posible (sin obstáculos).
# En la simulación real esto ocurre al principio de cada ciclo de escaneo.
mi_sensor.reading = 100.0

# scanFor() calcula la distancia euclidiana entre el sensor y el centro del círculo,
# le resta el radio del obstáculo, y verifica mediante atan2() si el círculo 
# se cruza con el cono de visión de 22.5 grados del sensor.
mi_sensor.scanFor(obstaculo_mock)

# La matemática predice: Distancia euclidiana = 15. Restamos el radio de 5.
# Por lo tanto, el rayo choca con el borde más cercano del círculo a exactamente 10.0 cm.
print(f"Lectura real calculada por el sensor IR: {mi_sensor.reading:.2f} cm")
""")


add_md(nb, """---
### Paso 2: Importar el Controlador de Subsunción
La siguiente celda oculta contiene tu código real de `Map_c` y `Controller_c`, incluyendo la Red Neuronal y la Lógica del Árbitro.""")

# Inyectar el código del controlador
add_code(nb, ctrl_code_source)

add_md(nb, """---
### Módulo 3: El Árbitro de Subsunción (`Controller_c.update`)
Vamos a probar cómo la capa L0 (Control Proporcional a la Meta) se comporta cuando no hay obstáculos, y cómo la capa L3 (Escape) la silencia si falsificamos una alta densidad en el mapa de memoria.
""")

add_code(nb, """# --- MÓDULO 3: PRUEBA DEL ÁRBITRO DE SUBSUNCIÓN ---
# Instanciamos el controlador inteligente que contiene todas las capas L0-L3.
mi_controlador = Controller_c()

# Definimos una meta ficticia alejada en el cuadrante positivo.
objetivo_mock = [100.0, 100.0]

# ==========================================
# PRUEBA 1: CAMINO LIMPIO (Gana la Capa L0)
# ==========================================
# Vaciamos a la fuerza el grid bidimensional de "memoria a corto plazo" del robot.
# Al llenarlo de ceros, el robot cree que nunca ha estado aquí.
mi_controlador.map_visits.map[:] = 0

# La función update() evalúa todas las capas en orden de prioridad top-down.
vl, vr = mi_controlador.update(mi_robot, objetivo_mock)
print("PRUEBA 1 (Camino Limpio - Memoria Vacía):")
print(f"Capa vencedora en el árbitro: {mi_controlador._last_decision}")
# Si gana L0, veremos una velocidad de avance mezclada con un giro proporcional hacia el objetivo.
print(f"Motor Izquierdo: {vl:.2f}, Motor Derecho: {vr:.2f}\\n")

# ==========================================
# PRUEBA 2: ATASCO DE MEMORIA (Gana la Capa L3)
# ==========================================
# Ahora inyectamos un valor falso muy alto (300 visitas) en la posición actual exacta del robot.
# El umbral interno del robot (LOOP_TH) es típicamente 200.
x_grid = int(mi_robot.x / mi_controlador.map_visits.map_res)
y_grid = int(mi_robot.y / mi_controlador.map_visits.map_res)
mi_controlador.map_visits.map[x_grid, y_grid] = 300

# Volvemos a evaluar el controlador con las mismas entradas (Mismo robot, misma meta).
vl_2, vr_2 = mi_controlador.update(mi_robot, objetivo_mock)
print("PRUEBA 2 (Atrapado en un laberinto - Densidad de Memoria alta):")
print(f"Capa vencedora en el árbitro: {mi_controlador._last_decision}")
# La Capa L3 se activa por el umbral y emite un comando de "Giro Ciego para Escapar", 
# anulando completamente el deseo de la Capa L0 de ir a la meta.
print(f"Motor Izquierdo: {vl_2:.2f}, Motor Derecho: {vr_2:.2f}")
""")

# Guardar el Notebook
with open('/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Tutorial_Interactivo_2_CodigoReal.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print("Tutorial_Interactivo_2_CodigoReal.ipynb generated successfully!")
