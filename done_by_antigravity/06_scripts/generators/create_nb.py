import json
import os

notebook = {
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

def add_md(text):
    # Ensure source is a list of strings ending with newlines, but handle the last one carefully
    lines = text.split('\n')
    source = [line + "\n" for line in lines[:-1]]
    if lines:
        source.append(lines[-1])
    notebook["cells"].append({
        "cell_type": "markdown",
        "metadata": {},
        "source": source
    })

def add_code(text):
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

add_md("""# Explicación Detallada: Control por Subsunción y Perceptrón

Este notebook sirve como guía interactiva y profunda de la arquitectura implementada en el proyecto de Robótica.
Está diseñado para ser presentado ante un panel de evaluación (nivel de maestría), explicando línea por línea la física del simulador, el dominio robótico y los algoritmos del controlador.

## 1. El Dominio: Cinemática Diferencial y Sensores IR
El robot simulado utiliza **Tracción Diferencial**, donde la velocidad de cada rueda ($V_L$ y $V_R$) dicta el movimiento.
Además, utiliza **Sensores Infrarrojos (IR)** modelados geométricamente mediante Raycasting.""")

add_md("""### Cinemática Diferencial (Clase `Robot_c`)
La función `updatePosition` realiza la **Cinemática Directa**. Calcula la velocidad local y la multiplica por una **Matriz de Rotación 2D ($SO(2)$)** para actualizar el marco global (X, Y, Theta).""")

add_code("""def updatePosition(self, vl, vr):
    # Clamping de velocidades
    if vl > 1.0: vl = 1.0
    if vl < -1.0: vl = -1.0
    if vr > 1.0: vr = 1.0
    if vr < -1.0: vr = -1.0

    self.vl = vl
    self.vr = vr
    self.stall = -1

    # Matriz del movimiento del robot local (Forward y Rotacional)
    r_matrix = [(vl/2)+(vr/2), 0, (vr-vl)/self.wheel_sep]

    # Matriz para convertir referencia local a referencia global SO(2)
    k_matrix = [
        [ np.cos(self.theta), -np.sin(self.theta), 0],
        [ np.sin(self.theta),  np.cos(self.theta), 0],
        [ 0, 0, 1]
    ]

    result_matrix = np.matmul(k_matrix, r_matrix)

    self.x += result_matrix[0]
    self.y += result_matrix[1]
    self.theta += result_matrix[2]""")

add_md("""### Geometría de los Sensores (`ProxSensor_c`)
Los sensores IR utilizan trigonometría para verificar si un obstáculo circular intersecta su cono de visión de $22.5^\circ$ ($\pi/8$). 
El uso de `atan2(sin(x), cos(x))` permite delimitar el ángulo siempre entre $-\pi$ y $\pi$ de manera elegante.""")

add_code("""def scanFor(self, obstruction):
    # Escanear por posibles obstáculos (distancia Euclidiana)
    distance = np.sqrt( ((obstruction.x - self.x)**2) + ((obstruction.y - self.y)**2) )
    distance = distance - obstruction.radius

    if distance > self.max_range:
        return

    # Ángulo absoluto al obstáculo
    a2o = atan2( (obstruction.y - self.y), (obstruction.x - self.x) )

    # Ángulo relativo normalizado al eje del sensor
    angle_between = atan2( sin(self.theta - a2o), cos(self.theta - a2o) )
    angle_between = abs( angle_between )

    # Cono de visión de +- 22.5 grados
    if angle_between > np.pi/8:
        return

    if self.reading < 0 or distance < self.reading:
        self.reading = distance""")

add_md("""### El Entorno y Los Obstáculos (`Obstacle_c` y `crear_paredes_v2`)
Para simplificar la detección de colisiones, el simulador no utiliza polígonos complejos. Todos los obstáculos están representados matemáticamente como círculos (`Obstacle_c`). 
Para crear paredes rectas o laberintos, la función `crear_paredes_v2` interpola puntos a lo largo de una trayectoria y coloca círculos superpuestos de manera densa a lo largo del segmento.""")

add_code("""class Obstacle_c:
  def __init__(self, x_prop, y_prop, arena_size=200, radius=1, rot=0.0, max_obstacles=1):
    self.radius = radius
    rot_ang = rot * ((np.pi*2)/max_obstacles)
    rand_dist = np.random.uniform(0.1, .7) * (arena_size/2)
    
    if x_prop < 0 and y_prop < 0:
      self.x = (arena_size/2) + rand_dist*np.cos(rot_ang)
      self.y = (arena_size/2) + rand_dist*np.sin(rot_ang)
    else:
      self.x = x_prop
      self.y = y_prop

def crear_paredes_v2(trayectoria, num_puntos_por_segmento=50):
    puntos_totales = []
    if len(trayectoria) < 2:
        return trayectoria

    # Interpolación lineal para superponer círculos y formar una pared sólida
    for i in range(len(trayectoria) - 1):
        p_inicio = np.array(trayectoria[i])
        p_fin = np.array(trayectoria[i + 1])

        for t in np.linspace(0, 1, num_puntos_por_segmento, endpoint=False):
            punto_intermedio = p_inicio + t * (p_fin - p_inicio)
            puntos_totales.append(punto_intermedio.tolist())

    puntos_totales.append(trayectoria[-1])
    return puntos_totales""")

add_md("""---
## 2. El Controlador: Deep Dive

El `Controller_c` emplea una **Arquitectura de Subsunción** (Rodney Brooks, 1986). Capas independientes de comportamiento operan en paralelo, y las capas superiores "subsumen" (inhiben) a las inferiores.

### 2.1. Matemáticas Críticas: Normalización de Ángulos
Si el objetivo está a $10^\circ$ y el robot mira hacia $350^\circ$, una resta ingenua da $-340^\circ$. La operación de módulo lo convierte en $+20^\circ$, previniendo giros bruscos indeseados.""")

add_code("""def _angle_to_goal(self, robot, objetivo):
    dx = objetivo[0] - robot.x
    dy = objetivo[1] - robot.y
    err = np.arctan2(dy, dx) - robot.theta
    # Normalización al dominio [-pi, pi]
    return (err + np.pi) % (2 * np.pi) - np.pi""")

add_md("""### 2.2. Capa L0: Búsqueda del Objetivo (Controlador Proporcional)
Utiliza un controlador tipo $P$, donde la velocidad de giro es estrictamente proporcional al error angular calculado en el paso anterior.""")

add_code("""def _layer_L0_goal(self, robot, objetivo):
    err  = self._angle_to_goal(robot, objetivo)
    # Control P: u(t) = Kp * e(t)
    turn = self.K_TURN_GOAL * np.clip(err, -np.pi/2, np.pi/2)
    self._last_decision = 'L0_goal'
    
    # Motor mixing
    return (float(np.clip(self.V_NOMINAL - turn, -1, 1)),
            float(np.clip(self.V_NOMINAL + turn, -1, 1)))""")

add_md("""### 2.3. Capa L1: Integración del Aprendizaje Supervisado (Perceptrón)
El modelo entrenado offline `MLPRegressor` es altamente sensible a la distribución (Domain Shift). Por eso se aplica el `StandardScaler` a los datos simulados en centímetros antes de pasarlos al tensor de inferencia.""")

add_code("""def _wall_left(self, sensors):
    if not _PERCEPTRON_OK:
        return False
    with contextlib.redirect_stderr(_io.StringIO()):
        # Normalización Z-score (x - mu) / sigma
        x = _SCALER.transform(sensors.reshape(1, -1))
        pred = _MODEL.predict(x)[0]
        self._wall_prob = float(pred[0])
    # Se activa L1 si la probabilidad supera el umbral
    return pred[0] > self.WALL_PROB_TH""")

add_md("""### 2.4. Capa L2: Envolventes Dinámicas e Histéresis
Un problema clásico es el "ping-pong" (oscilación) cuando un obstáculo es perfectamente frontal. 
- La variable `AVOID_HOLD` obliga al robot a mantener la dirección elegida por 6 frames.
- El umbral de seguridad `D_SAFE_FRONT` se reduce dinámicamente según la `densidad` de obstáculos locales para que el robot pueda pasar por pasillos angostos.""")

add_code("""def _layer_L2_avoid(self, sensors, robot, objetivo):
    # D_SAFE dinámico para no congelarse en zonas densas
    densidad = int(np.sum(sensors < self.MAX_SENSOR * 0.5))
    if   densidad >= 6: d_front, d_side = self.D_SAFE_FRONT*0.5,  self.D_SAFE_SIDE*0.5
    elif densidad >= 4: d_front, d_side = self.D_SAFE_FRONT*0.75, self.D_SAFE_SIDE*0.75
    else:               d_front, d_side = self.D_SAFE_FRONT,      self.D_SAFE_SIDE

    front = min(sensors[0], sensors[7])
    side  = min(sensors[1], sensors[6])
    
    if not (front < d_front or side < d_side):
        self._avoid_left = 0
        return None

    # Histéresis: mantener la decisión de evasión por AVOID_HOLD frames
    if self._avoid_left == 0:
        min_left  = min(sensors[5], sensors[6])
        min_right = min(sensors[1], sensors[2])
        asimetria = min_left - min_right
        
        # Desempate usando el ángulo al objetivo
        if abs(asimetria) < 1.0:
            self._avoid_dir = 1 if self._angle_to_goal(robot, objetivo) > 0 else -1
        else:
            self._avoid_dir = 1 if asimetria > 0 else -1
        self._avoid_left = self.AVOID_HOLD

    self._avoid_left -= 1
    
    if self._avoid_dir > 0:
        return -self.V_AVOID, self.V_AVOID
    return self.V_AVOID, -self.V_AVOID""")

add_md("""### 2.5. Capa L3: Memoria Espacial y Escape (Anti-Local-Minima)
Para evitar que el robot quede atrapado en una forma de U (Ej: Escenario E4), se implementó un *Occupancy Grid* (`Map_c`).
Si la densidad de visitas en una ventana de 5x5 alrededor del robot supera `LOOP_TH` (200 frames), la capa de escape L3 toma el control total y ejecuta una rotación ciega durante 30 frames para salir de la trampa.""")

add_code("""def _layer_L3_escape(self, robot, objetivo):
    if self._escape_left == 0:
        self._escape_dir  = -1 if self._angle_to_goal(robot, objetivo) > 0 else 1
        self._escape_left = self.ESCAPE_LEN
        
    self._escape_left -= 1
    self._last_decision = 'L3_escape'
    w = self.W_ESCAPE * self._escape_dir
    
    # Resetear la memoria al finalizar el escape
    if self._escape_left == 0:
        self.map_visits.map[:] = 0
        
    return float(np.clip(-w, -1, 1)), float(np.clip(w, -1, 1))""")

add_md("""### 2.6. El Árbitro (Arquitectura de Subsunción)
El método `update` es el núcleo arquitectónico. Las capas son revisadas en estricto orden de prioridad descendente (L3 $\\rightarrow$ L2 $\\rightarrow$ L1 $\\rightarrow$ L0). La primera en activarse devuelve los comandos de motor y subsume a las demás.

**Diagrama de Flujo (Mermaid):**
```mermaid
flowchart TD
    Sensors --> L3_escape
    L3_escape -->|Si Densidad > 200| Motors
    L3_escape -.->|No| L2_avoid
    L2_avoid -->|Si Obstáculo < 11cm| Motors
    L2_avoid -.->|No| L1_wall
    L1_wall -->|Si Prob(Pared) > 0.6| Motors
    L1_wall -.->|No| L0_goal
    L0_goal --> Motors
```""")

add_code("""def update(self, robot, objetivo):
    if robot.desire == 1:
        return 0.0, 0.0

    # 1. Fase de Percepción y Filtro
    sensors = self._read_sensors(robot)
    self._update_map(robot, sensors)
    
    density = self.map_visits.density_around(robot.x, robot.y, win=self.LOOP_WIN)
    wall = self._wall_left(sensors)

    # 2. Fase de Subsunción Top-Down
    # Prioridad 4 (Máxima): Escape
    if self._escape_left > 0 or density > self.LOOP_TH:
        return self._layer_L3_escape(robot, objetivo)

    # Prioridad 3: Evasión Reactiva
    accion = self._layer_L2_avoid(sensors, robot, objetivo)
    if accion is not None:
        return accion

    # Prioridad 2: Perceptrón Supervisado
    if wall:
        return self._layer_L1_wall(sensors)

    # Prioridad 1 (Base): Búsqueda de objetivo
    return self._layer_L0_goal(robot, objetivo)""")

add_md("""---
## 3. Comparación y Mejoras (Criterios de Rúbrica: Superior)

### Aprendizaje Supervisado vs. Control Jerárquico Reactivo
- **El Perceptrón (L1)** brilla en entornos conocidos como pasillos suaves (Escenario E5). Aprende la relación no-lineal y genera un avance estable, evitando la oscilación clásica de los controladores puramente reactivos.
- **La Capa Reactiva (L2)** es el salvavidas. Los modelos supervisados fallan estrepitosamente en distribuciones *Out-Of-Distribution* (Ej: una esquina de 90 grados repentina). Al ubicar a `L2` con mayor prioridad que `L1`, garantizamos seguridad.

### Limitaciones Identificadas y Mejoras Arquitectónicas
1. **Modelo Asimétrico:** `L1` solo sabe seguir paredes por la izquierda. Esto retrasa la solución en mapas como E2. **Solución:** Re-entrenar el perceptrón espejeando los sensores en data augmentation, o instanciar `L1_wall_right` alimentándolo con un array invertido en runtime.
2. **Escape Ciego (Heurístico):** `L3` rota al robot sin consciencia espacial. Esto puede hacer que el robot vuelva a ingresar al mismo callejón sin salida (Ej: E4) obligando a un re-disparo de `L3`. **Solución:** Integrar un método **DWA (Dynamic Window Approach)** que muestree trayectorias futuras y elija activamente una que minimice la densidad en el `Map_c`, sacándolo inteligentemente de la trampa.""")

with open("/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Explicacion_Pry_Parte1.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print("Notebook generated successfully at /Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Explicacion_Pry_Parte1.ipynb")
