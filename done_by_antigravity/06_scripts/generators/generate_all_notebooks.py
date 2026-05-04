import json
import urllib.request
import urllib.parse
import base64

import os

def get_graph_b64(dot_string, filename):
    url = "https://quickchart.io/graphviz?format=png&graph=" + urllib.parse.quote(dot_string)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        png_data = response.read()
    
    # Also save the actual PNG file to disk for the user's presentation
    os.makedirs("diagrams", exist_ok=True)
    with open(f"diagrams/{filename}", "wb") as f:
        f.write(png_data)
        
    return base64.b64encode(png_data).decode('utf-8')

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

def add_md(notebook, text, attachments=None):
    lines = text.split('\n')
    source = [line + "\n" for line in lines[:-1]]
    if lines:
        source.append(lines[-1])
    cell = {
        "cell_type": "markdown",
        "metadata": {},
        "source": source
    }
    if attachments:
        cell["attachments"] = attachments
    notebook["cells"].append(cell)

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

# ==========================================
# Notebook 1: Intro Conceptos Robotica
# ==========================================
nb_intro = init_notebook()
add_md(nb_intro, """# Introducción a Robótica, Subsunción y Perceptrones
**Para Principiantes**

Si es la primera vez que ves estos temas, este notebook te llevará paso a paso desde los conceptos básicos de cómo se mueve un robot, hasta cómo piensa usando una arquitectura inspirada en insectos combinada con Inteligencia Artificial.""")

add_md(nb_intro, """---
## 1. El Dominio: ¿Qué es un Robot Diferencial y cómo ve el mundo?

Imagina una silla de ruedas manual o una aspiradora Roomba. Estos son **Robots de Tracción Diferencial**.
No tienen un volante para girar. En su lugar, tienen dos ruedas independientes (Izquierda y Derecha).
- Si ambas ruedas avanzan a la misma velocidad, el robot va en **línea recta**.
- Si la rueda izquierda va hacia atrás y la derecha hacia adelante, el robot **gira sobre su propio eje**.

Para "ver" el mundo, el robot de nuestro proyecto usa **Sensores Infrarrojos (IR)**. Emite luz invisible y mide cuánto tarda en rebotar. Si rebota muy rápido, significa que hay un obstáculo cerca. El robot tiene 8 de estos sensores distribuidos en círculo a su alrededor.""")

add_md(nb_intro, """---
## 2. El Problema Histórico: El cuello de botella de la IA Clásica

Hace décadas, los científicos programaban robots usando el paradigma **SPA (Sense-Plan-Act)**:
1. **Sense (Sentir):** Leer todos los sensores y crear un mapa 3D perfecto del entorno.
2. **Plan (Planear):** Usar algoritmos matemáticos complejos para dibujar la ruta perfecta.
3. **Act (Actuar):** Enviar comandos a los motores.

**El Problema:** La fase de "Planear" requería demasiados cálculos. Si una persona se atravesaba de repente, el robot seguía "pensando" en su ruta antigua y terminaba chocando. Era muy lento y propenso a fallar en entornos dinámicos.""")

add_md(nb_intro, """---
## 3. La Revolución: Arquitectura de Subsunción (Rodney Brooks)

En 1986, un científico del MIT llamado Rodney Brooks inventó la **Arquitectura de Subsunción**.
El robot se divide en "Capas de comportamiento" paralelas.
- Las capas más bajas hacen tareas básicas (como evadir un golpe).
- Las capas altas hacen tareas complejas (como ir a una puerta).
- **La magia:** Si una capa inferior detecta peligro, tiene permiso de **silenciar (subsumir)** a la capa superior y tomar control total de los motores.""")

dot_subsumption = '''
digraph SPA_vs_Subsumption {
    rankdir=LR;
    node [fontname="Helvetica", shape=box, style=filled, fillcolor=white];
    
    subgraph cluster_0 {
        label="La IA Clásica (Lenta)";
        color=red;
        fillcolor="#ffebee";
        style=filled;
        Sensores -> CrearMapa3D -> PensarRuta -> Motores;
    }
    
    subgraph cluster_1 {
        label="Subsunción (Rápida - Reflejos)";
        color=green;
        fillcolor="#e8f5e9";
        style=filled;
        
        Sens -> "Capa de Supervivencia\\n(¡Esquivar ya!)" -> Mot;
        Sens -> "Capa de Objetivos\\n(Buscar el tesoro)" -> Mot;
        
        "Capa de Supervivencia\\n(¡Esquivar ya!)" -> "Capa de Objetivos\\n(Buscar el tesoro)" [label="  Inhibe y silencia", color=red, style=dashed, fontcolor=red];
    }
}
'''
print("Generating image 1...")
img1_b64 = get_graph_b64(dot_subsumption, "diagrama_SPA_vs_Subfuncion.png")
add_md(nb_intro, '### Comparativa Visual:\n![Diagrama 1](attachment:img1.png)', attachments={"img1.png": {"image/png": img1_b64}})


add_md(nb_intro, """---
## 4. Nuestra Solución: IA + Instintos Reactivos

En nuestro proyecto, hemos llevado esta idea un paso más allá. Hemos creado un robot híbrido que combina la velocidad de la Subsunción con la inteligencia de una **Red Neuronal (Machine Learning)**.

Nuestra solución tiene 4 capas organizadas de mayor a menor prioridad:

1. **Capa 4 (Máxima Prioridad) - El Antitrabazón (`L3_escape`):** 
   El robot tiene memoria. Si nota que lleva mucho tiempo en el mismo pedazo de suelo (atrapado en un laberinto en U), toma el control para desatascarse.
   
2. **Capa 3 - El Reflejo de Supervivencia (`L2_avoid`):**
   Si un sensor detecta algo a menos de 11 centímetros, frena en seco y gira. Es pura matemática reactiva para nunca chocar.

3. **Capa 2 - La Inteligencia Artificial (`L1_wall`):**
   Aquí usamos un **Perceptrón Multicapa**. El modelo aprendió que, si ve una pared a su izquierda, debe conducir suavemente en paralelo a ella. Hace el movimiento elegante.

4. **Capa 1 (Base) - Ir a la meta (`L0_goal`):**
   Avanza hacia su meta final en línea recta si el camino está libre.""")

dot_project = '''
digraph Project_Architecture {
    rankdir=TB;
    node [fontname="Helvetica", shape=box, style=filled, fillcolor=white, color="#333333", penwidth=2];
    
    Sensores [label="Cámaras / Sensores IR", shape=oval, fillcolor="#e1bee7"];
    Motores [label="Ruedas del Robot", shape=oval, fillcolor="#e1bee7"];
    
    L3 [label="Capa 4 (Antitrabazón)\\nPrioridad Absoluta", fillcolor="#ffcdd2", shape=component];
    L2 [label="Capa 3 (Reflejo de Evasión)\\n¡Frena, hay un muro!", fillcolor="#ffe0b2", shape=component];
    L1 [label="Capa 2 (Red Neuronal IA)\\nSigue la pared con elegancia", fillcolor="#fff9c4", shape=component];
    L0 [label="Capa 1 (Ir a la meta)\\nCamino despejado", fillcolor="#c8e6c9", shape=component];
    
    Sensores -> L3; Sensores -> L2; Sensores -> L1; Sensores -> L0;
    
    L3 -> Motores [color="#d32f2f", penwidth=3, label=" Actúa"];
    L2 -> Motores [color="#f57c00", penwidth=2];
    L1 -> Motores [color="#fbc02d", penwidth=2];
    L0 -> Motores [color="#388e3c", penwidth=2];
    
    L3 -> L2 [style=dashed, color=red, label=" Subsume"];
    L2 -> L1 [style=dashed, color=red, label=" Subsume"];
    L1 -> L0 [style=dashed, color=red, label=" Subsume"];
}
'''
print("Generating image 2...")
img2_b64 = get_graph_b64(dot_project, "diagrama_Arquitectura_Robot.png")
add_md(nb_intro, '### Arquitectura del Robot del Proyecto:\n![Diagrama 2](attachment:img2.png)', attachments={"img2.png": {"image/png": img2_b64}})

add_md(nb_intro, """---
## 5. Conceptos Avanzados: Lo que aprendimos al programarlo

Al construir este robot, nos topamos con tres problemas clásicos de la ingeniería robótica. Aquí explicamos la intuición de cómo los resolvimos:

### A. El Efecto "Ping-Pong" (Histéresis)
**El problema:** Si el robot tiene un obstáculo *exactamente* frente a él, su reflejo dice: "Gira a la izquierda". Pero al girar un milímetro, el obstáculo queda a su derecha, disparando el reflejo: "Gira a la derecha". El robot se queda temblando en el sitio sin avanzar.
**La Solución:** Le dimos al robot "terquedad" matemática (conocida en física como **Histéresis**). Si decide evadir hacia un lado, su código lo obliga a mantener esa decisión ciegamente durante un tiempo mínimo. Esto rompe la simetría y le permite escapar.

### B. "Domain Shift" o Cambio de Dominio en la IA
**El problema:** Entrenamos a nuestra Red Neuronal en un simulador perfecto, pero al conectarla al controlador, se estrellaba. ¿Por qué? Porque los números crudos que arrojaban los sensores en tiempo real tenían una escala ligeramente diferente.
**La Solución:** Las inteligencias artificiales sufren de *Domain Shift* (colapsan si ven datos en un formato inesperado). La solución fue usar **Estandarización (Z-Score)**, un filtro matemático que normaliza las lecturas de los sensores en tiempo real para que se vean exactamente como los datos que la IA memorizó durante su entrenamiento.

### C. La trampa de los Laberintos en "U" (Mínimos Locales)
**El problema:** La regla de oro de la Arquitectura de Subsunción Pura es que el robot *no debe tener memoria a largo plazo*, solo reflejos del presente. Pero si lo metes en un callejón sin salida con forma de U, el robot esquivará la pared izquierda, luego la derecha, y así infinitamente, atrapado persiguiendo su cola.
**La Solución:** Rompimos la regla y le dimos **Memoria Espacial (Occupancy Grid)** en la Capa 4 (La de Máxima Prioridad). El robot deja un "rastro de olor" virtual por donde camina. Si detecta que la densidad del rastro es muy alta (lleva mucho tiempo atascado en el mismo metro cuadrado), se da cuenta de que está atrapado en un laberinto en U, apaga sus instintos normales, y ejecuta una maniobra de rotación ciega para escapar.""")

add_md(nb_intro, """---
### Conclusión: ¿Por qué no usar solo Inteligencia Artificial para todo?
Las Redes Neuronales son asombrosas, pero tienen un problema crítico: Si ven algo para lo que no fueron entrenadas (por ejemplo, una esquina de un ángulo extraño), colapsan y chocan.

Al meter a la IA dentro de una **Capa Intermedia (Capa 2)** de nuestra Arquitectura de Subsunción, obtenemos lo mejor de ambos mundos:
- Usamos la **Capa 2 (IA)** para navegar con elegancia y suavidad.
- Pero si la IA se equivoca y está a punto de estrellar al robot, la **Capa 3 (Reflejo Reactivo)** interviene instantáneamente, *subsume* a la IA y salva al robot de la colisión.""")

with open("/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Intro_Conceptos_Robotica.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb_intro, f, indent=1, ensure_ascii=False)


# ==========================================
# Notebook 2: Explicacion_Pry_Parte1 (Deep Dive)
# ==========================================
print("Updating Deep Dive notebook...")
nb_deep = init_notebook()
add_md(nb_deep, """# Explicación Detallada: Control por Subsunción y Perceptrón

Este notebook sirve como guía interactiva y profunda de la arquitectura implementada en el proyecto de Robótica.
Está diseñado para ser presentado ante un panel de evaluación (nivel de maestría), explicando línea por línea la física del simulador, el dominio robótico y los algoritmos del controlador.""")

dot_deep_arch = '''
digraph SubsumptionArchitecture {
    rankdir=TB;
    node [fontname="Helvetica", shape=box, style=filled, fillcolor=white, color="#333333", penwidth=2];
    edge [fontname="Helvetica", color="#555555", penwidth=1.5];

    subgraph cluster_perception {
        label = "Perception & Memory";
        style=filled; fillcolor="#f0f4f8"; color="#aab7c4";
        Sensors [label="8x IR Proximity Sensors\\n(Raw Data)"];
        EMA [label="Exponential Moving\\nAverage (EMA) Filter"];
        Perceptron [label="MLPRegressor Model\\n(scaler + model)"];
        Map [label="Map_c\\nSpatial Occupancy Grid"];
        
        Sensors -> EMA;
        EMA -> Perceptron [label="Normalized 8D vector"];
        EMA -> Map [label="Raycasting & Pose"];
    }

    subgraph cluster_subsumption {
        label = "Subsumption Layers (Decision)";
        style=filled; fillcolor="#eef9f0"; color="#a5d6a7";
        L3 [label="L3_escape (Priority 4)\\nAnti-loop heuristic", fillcolor="#ffcdd2", shape=component];
        L2 [label="L2_avoid (Priority 3)\\nReactive Obstacle Evasion", fillcolor="#ffe0b2", shape=component];
        L1 [label="L1_wall (Priority 2)\\nSupervised Wall Following", fillcolor="#fff9c4", shape=component];
        L0 [label="L0_goal (Priority 1)\\nDefault Goal Seeking", fillcolor="#c8e6c9", shape=component];
    }

    Actuators [label="Motor Command\\n(vl, vr)", shape=oval, fillcolor="#e1bee7"];
    Map -> L3 [label="density > 200"];
    EMA -> L2 [label="d_front < 11cm"];
    Perceptron -> L1 [label="P(wall) > 0.6"];
    Pose [label="Robot Pose & Goal"]; Pose -> L0;
    
    L3 -> Actuators [color="#d32f2f", penwidth=3];
    L2 -> Actuators [color="#f57c00", penwidth=2];
    L1 -> Actuators [color="#fbc02d", penwidth=2];
    L0 -> Actuators [color="#388e3c", penwidth=2];
    
    L3 -> L2 [style=dashed, color=red, label="Subsumes"];
    L2 -> L1 [style=dashed, color=red, label="Subsumes"];
    L1 -> L0 [style=dashed, color=red, label="Subsumes"];
}
'''
print("Generating image 3...")
img3_b64 = get_graph_b64(dot_deep_arch, "diagrama_Flujo_Sensores_a_Motores.png")
add_md(nb_deep, '### Diagrama Arquitectónico Global\n![Diagrama 3](attachment:img3.png)', attachments={"img3.png": {"image/png": img3_b64}})

dot_code_mapping = '''
digraph CodeMapping {
    rankdir=LR;
    node [fontname="Courier", shape=note, style=filled, fillcolor="#eceff1", color="#607d8b", penwidth=2];
    edge [fontname="Helvetica", color="#78909c", penwidth=1.5];

    subgraph cluster_simulation {
        label = "Simulation Engine";
        style=filled; fillcolor="#e3f2fd"; color="#90caf9"; fontname="Helvetica-Bold";
        Sim_Sensors [label="ProxSensor_c\\n.scanFor()"];
        Sim_Robot [label="Robot_c\\n.updatePosition()"];
    }

    subgraph cluster_controller {
        label = "Controller_c Class";
        style=filled; fillcolor="#e8f5e9"; color="#a5d6a7"; fontname="Helvetica-Bold";
        
        node [fillcolor="#ffffff"];
        Sensors [label="_read_sensors()"];
        Memory [label="Map_c\\n.density_around()"];
        Perceptron [label="_wall_left()"];
        
        L3 [label="_layer_L3_escape()", fillcolor="#ffcdd2"];
        L2 [label="_layer_L2_avoid()", fillcolor="#ffe0b2"];
        L1 [label="_layer_L1_wall()", fillcolor="#fff9c4"];
        L0 [label="_layer_L0_goal()", fillcolor="#c8e6c9"];
        
        Arbitrator [label="update()\\n[Arbitrator]", shape=box, fillcolor="#b39ddb", fontname="Courier-Bold"];
    }

    Sim_Sensors -> Sensors;
    Sensors -> Memory;
    Sensors -> Perceptron;
    
    Memory -> L3;
    Sensors -> L2;
    Perceptron -> L1;
    
    L3 -> Arbitrator;
    L2 -> Arbitrator;
    L1 -> Arbitrator;
    L0 -> Arbitrator;
    
    Arbitrator -> Sim_Robot [label=" returns (vl, vr)"];
}
'''
print("Generating image 4 (Code Mapping)...")
img4_b64 = get_graph_b64(dot_code_mapping, "diagrama_Arquitectura_Codigo.png")
add_md(nb_deep, '### Mapa Arquitectura-a-Código\nEste diagrama vincula el flujo lógico directamente con los métodos exactos (las piezas de código) del controlador y el simulador:\n![Diagrama 4](attachment:img4.png)', attachments={"img4.png": {"image/png": img4_b64}})

add_md(nb_deep, """## 1. El Dominio: Cinemática Diferencial y Sensores IR
El robot simulado utiliza **Tracción Diferencial**, donde la velocidad de cada rueda ($V_L$ y $V_R$) dicta el movimiento.
Además, utiliza **Sensores Infrarrojos (IR)** modelados geométricamente mediante Raycasting.""")

add_md(nb_deep, """### Cinemática Diferencial (Clase `Robot_c`)
La función `updatePosition` realiza la **Cinemática Directa**. Calcula la velocidad local y la multiplica por una **Matriz de Rotación 2D ($SO(2)$)** para actualizar el marco global (X, Y, Theta).""")

add_code(nb_deep, """def updatePosition(self, vl, vr):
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

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **`np.matmul(k_matrix, r_matrix)`:** Realiza el producto punto entre la matriz de rotación y el vector de velocidad. Mapea la velocidad pura de las ruedas hacia el plano cartesiano $X, Y$.
- **`np.sin` y `np.cos`:** Funciones trigonométricas de Numpy utilizadas para construir el Grupo Especial Ortogonal en 2D, comúnmente llamado matriz $SO(2)$, que rota vectores sin cambiar su magnitud.""")

add_md(nb_deep, """### Geometría de los Sensores (`ProxSensor_c`)
Los sensores IR utilizan trigonometría para verificar si un obstáculo circular intersecta su cono de visión de $22.5^\circ$ ($\pi/8$). 
El uso de `atan2(sin(x), cos(x))` permite delimitar el ángulo siempre entre $-\pi$ y $\pi$ de manera elegante.""")

add_code(nb_deep, """def scanFor(self, obstruction):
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

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **`np.sqrt(dx**2 + dy**2)`:** Calcula la distancia Euclidiana (línea recta) mediante el Teorema de Pitágoras entre el sensor y el centro del obstáculo.
- **`atan2(y, x)`:** Es crucial usar `atan2` en lugar de la función arco-tangente normal (`atan`). `atan2` toma en cuenta los signos de *y* y *x* para devolver el ángulo exacto en el cuadrante correcto (entre $-\pi$ y $\pi$), evitando ambigüedades matemáticas.
- **`abs(...) > np.pi/8`:** El umbral de $\pi/8$ equivale exactamente a $22.5^\circ$. Este bloque rechaza cualquier obstáculo que esté fuera de un "cono" de visión de $45^\circ$ ($22.5^\circ$ hacia cada lado del eje central del sensor).""")

add_md(nb_deep, """### El Entorno y Los Obstáculos (`Obstacle_c` y `crear_paredes_v2`)
Para simplificar la detección de colisiones, el simulador no utiliza polígonos complejos. Todos los obstáculos están representados matemáticamente como círculos (`Obstacle_c`). 
Para crear paredes rectas o laberintos, la función `crear_paredes_v2` interpola puntos a lo largo de una trayectoria y coloca círculos superpuestos de manera densa a lo largo del segmento.""")

add_code(nb_deep, """class Obstacle_c:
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

add_md(nb_deep, """---
## 2. El Controlador: Deep Dive

El `Controller_c` emplea una **Arquitectura de Subsunción** (Rodney Brooks, 1986). Capas independientes de comportamiento operan en paralelo, y las capas superiores "subsumen" (inhiben) a las inferiores.

### 2.1. Matemáticas Críticas: Normalización de Ángulos
Si el objetivo está a $10^\circ$ y el robot mira hacia $350^\circ$, una resta ingenua da $-340^\circ$. La operación de módulo lo convierte en $+20^\circ$, previniendo giros bruscos indeseados.""")

add_code(nb_deep, """def _angle_to_goal(self, robot, objetivo):
    dx = objetivo[0] - robot.x
    dy = objetivo[1] - robot.y
    err = np.arctan2(dy, dx) - robot.theta
    # Normalización al dominio [-pi, pi]
    return (err + np.pi) % (2 * np.pi) - np.pi""")

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **`np.arctan2`:** Calcula hacia dónde tiene que mirar el robot para encarar directamente la meta.
- **`% (2 * np.pi)`:** El operador de módulo (`%`) en Python es mágico porque maneja números negativos devolviendo siempre un valor positivo (a diferencia de lenguajes como C). Al sumar $\pi$, aplicar módulo de $2\pi$ y restar $\pi$, forzamos matemáticamente que el error angular siempre viva en el rango numérico continuo de $[-180^\circ, 180^\circ]$ ($[-\pi, \pi]$). Esto previene que el robot dé una vuelta entera sobre sí mismo para ir a un objetivo que estaba a su lado.""")

add_md(nb_deep, """### 2.2. Capa L0: Búsqueda del Objetivo (Controlador Proporcional)
Utiliza un controlador tipo $P$, donde la velocidad de giro es estrictamente proporcional al error angular calculado en el paso anterior.""")

add_code(nb_deep, """def _layer_L0_goal(self, robot, objetivo):
    err  = self._angle_to_goal(robot, objetivo)
    # Control P: u(t) = Kp * e(t)
    turn = self.K_TURN_GOAL * np.clip(err, -np.pi/2, np.pi/2)
    self._last_decision = 'L0_goal'
    
    # Motor mixing
    return (float(np.clip(self.V_NOMINAL - turn, -1, 1)),
            float(np.clip(self.V_NOMINAL + turn, -1, 1)))""")

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **Controlador Proporcional ($P$):** La ecuación $u(t) = K_p * e(t)$ es la base de la Teoría de Control clásica. Aquí `turn` (la acción de control o velocidad de giro) es directamente proporcional al error `err`.
- **`np.clip(valor, min, max)`:** Esta función de Python recorta un número para que nunca se salga del límite asignado. Primero recorta el error angular para no intentar giros excesivamente bruscos ($> 90^\circ$). Luego vuelve a recortar la velocidad final del motor entre $[-1, 1]$ porque el software del simulador crashearía si recibe voltajes imposibles.""")

add_md(nb_deep, """### 2.3. Capa L1: Integración del Aprendizaje Supervisado (Perceptrón)
El modelo entrenado offline `MLPRegressor` es altamente sensible a la distribución (Domain Shift). Por eso se aplica el `StandardScaler` a los datos simulados en centímetros antes de pasarlos al tensor de inferencia.""")

add_code(nb_deep, """def _wall_left(self, sensors):
    if not _PERCEPTRON_OK:
        return False
    with contextlib.redirect_stderr(_io.StringIO()):
        # Normalización Z-score (x - mu) / sigma
        x = _SCALER.transform(sensors.reshape(1, -1))
        pred = _MODEL.predict(x)[0]
        self._wall_prob = float(pred[0])
    # Se activa L1 si la probabilidad supera el umbral
    return pred[0] > self.WALL_PROB_TH""")

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **`_SCALER.transform`:** Los modelos de Machine Learning (como nuestro `MLPRegressor`) aprenden la media y varianza específica de su set de datos original de entrenamiento. Esta función aplica estandarización Z-score ($z = \\frac{x - \mu}{\sigma}$) en tiempo real a las lecturas del simulador. Sin esto, la red neuronal "alucinaría" porque la escala numérica del simulador es diferente a los datos con los que entrenó (problema de *Domain Shift*).
- **`.reshape(1, -1)`:** Scikit-Learn exige explícitamente que las entradas de inferencia sean matrices 2D estructuradas como `(Número de Lotes x Número de Características)`. Esto convierte nuestro simple vector 1D de 8 sensores en una matriz compatible de $1 \\times 8$.
- **`contextlib.redirect_stderr`:** Captura y silencia los molestos "Warnings" de la consola generados por discrepancias de versión en Scikit-Learn durante la ejecución del evaluador.""")

add_md(nb_deep, """### 2.4. Capa L2: Envolventes Dinámicas e Histéresis
Un problema clásico es el "ping-pong" (oscilación) cuando un obstáculo es perfectamente frontal. 
- La variable `AVOID_HOLD` obliga al robot a mantener la dirección elegida por 6 frames.
- El umbral de seguridad `D_SAFE_FRONT` se reduce dinámicamente según la `densidad` de obstáculos locales para que el robot pueda pasar por pasillos angostos.""")

add_code(nb_deep, """def _layer_L2_avoid(self, sensors, robot, objetivo):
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

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **`np.sum(sensors < umbral)`:** Cuenta cuántos de los 8 sensores están detectando objetos peligrosamente cerca de golpe. Es una operación booleana vectorizada rapidísima en nivel de máquina. Si el array es `[True, False, True]`, la suma da `2`. Esto le permite al robot darse cuenta de si está en un espacio abierto o ahogado en un pasillo denso.
- **Histéresis (`AVOID_HOLD`):** En ingeniería de control de hardware, la histéresis evita oscilaciones destructivas. Sin ella, si un obstáculo está perfectamente centrado frente al robot, decidiría "Girar Izquierda" en el frame 1, pero al girar, el obstáculo pasaría inmediatamente a su lado derecho, disparando "Girar Derecha" en el frame 2. El robot se congelaría temblando en el sitio. La variable `_avoid_left` fuerza matemáticamente al código a aferrarse a la primera decisión durante 6 frames seguidos para romper la simetría.""")

add_md(nb_deep, """### 2.5. Capa L3: Memoria Espacial y Escape (Anti-Local-Minima)
Para evitar que el robot quede atrapado en una forma de U (Ej: Escenario E4), se implementó un *Occupancy Grid* (`Map_c`).
Si la densidad de visitas en una ventana de 5x5 alrededor del robot supera `LOOP_TH` (200 frames), la capa de escape L3 toma el control total y ejecuta una rotación ciega durante 30 frames para salir de la trampa.""")

add_code(nb_deep, """def _layer_L3_escape(self, robot, objetivo):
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

add_md(nb_deep, """**🧠 Intuición y Funciones Clave:**
- **`self.map_visits.map[:] = 0`:** Operador de slicing en Numpy. Formatea toda la grilla espacial de memoria (la matriz bi-dimensional 50x50) poniéndola en cero absoluto de un solo golpe en la RAM, siendo inmensamente más eficiente que iterar con bucles lógicos `for`.
- **Rotación Ciega:** A diferencia de L2 (que esquiva suavemente y con tracción), L3 actúa presa del pánico. Desactiva toda la tracción lineal ($V=0$) y aplica velocidad angular pura en direcciones opuestas para cada rueda ($w, -w$). El robot gira sobre su propio centro de gravedad ciegamente para desatascarse de geometrías de trampa U.""")

add_md(nb_deep, """### 2.6. El Árbitro (Arquitectura de Subsunción)
El método `update` es el núcleo arquitectónico. Las capas son revisadas en estricto orden de prioridad descendente (L3 $\\rightarrow$ L2 $\\rightarrow$ L1 $\\rightarrow$ L0). La primera en activarse devuelve los comandos de motor y subsume a las demás.""")

add_code(nb_deep, """def update(self, robot, objetivo):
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

add_md(nb_deep, """**🧠 Intuición del Árbitro de Arquitectura:**
- La genialidad de Brooks radica en lo absurdamente simple que es este código. Funciona porque las sentencias `if` de prioridad están apiladas secuencialmente y terminan con un `return` duro de Python. 
- Si L3 se dispara (`density > LOOP_TH`), la función invoca `return` y acaba instantáneamente. ¡El intérprete de Python ignora físicamente la existencia del código de las Redes Neuronales (L1), las de Evasión (L2) o la Meta (L0) durante ese ciclo del reloj! Esto garantiza matemáticamente que L3 tenga **autoridad de control y subsumisión absoluta** sobre los instintos básicos del robot.""")

add_md(nb_deep, """---
## 3. Comparación y Mejoras (Criterios de Rúbrica: Superior)

### Aprendizaje Supervisado vs. Control Jerárquico Reactivo
- **El Perceptrón (L1)** brilla en entornos conocidos como pasillos suaves (Escenario E5). Aprende la relación no-lineal y genera un avance estable, evitando la oscilación clásica de los controladores puramente reactivos.
- **La Capa Reactiva (L2)** es el salvavidas. Los modelos supervisados fallan estrepitosamente en distribuciones *Out-Of-Distribution* (Ej: una esquina de 90 grados repentina). Al ubicar a `L2` con mayor prioridad que `L1`, garantizamos seguridad.

### Limitaciones Identificadas y Mejoras Arquitectónicas
1. **Modelo Asimétrico:** `L1` solo sabe seguir paredes por la izquierda. Esto retrasa la solución en mapas como E2. **Solución:** Re-entrenar el perceptrón espejeando los sensores en data augmentation, o instanciar `L1_wall_right` alimentándolo con un array invertido en runtime.
2. **Escape Ciego (Heurístico):** `L3` rota al robot sin consciencia espacial. Esto puede hacer que el robot vuelva a ingresar al mismo callejón sin salida (Ej: E4) obligando a un re-disparo de `L3`. **Solución:** Integrar un método **DWA (Dynamic Window Approach)** que muestree trayectorias futuras y elija activamente una que minimice la densidad en el `Map_c`, sacándolo inteligentemente de la trampa.""")

with open("/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Explicacion_Pry_Parte1.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb_deep, f, indent=1, ensure_ascii=False)

print("All notebooks generated successfully with embedded images!")
