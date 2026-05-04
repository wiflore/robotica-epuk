import json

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

add_md("""# Introducción a Robótica, Subsunción y Perceptrones
**Para Principiantes**

Si es la primera vez que ves estos temas, este notebook te llevará paso a paso desde los conceptos básicos de cómo se mueve un robot, hasta cómo piensa usando una arquitectura inspirada en insectos combinada con Inteligencia Artificial.

Para visualizar los diagramas, instalaremos e importaremos `graphviz`.
*(Nota: Si no lo tienes instalado a nivel sistema, puedes requerir instalar el binario de graphviz en tu SO).*""")

add_code("""!pip install graphviz
from graphviz import Source
from IPython.display import display""")

add_md("""---
## 1. El Dominio: ¿Qué es un Robot Diferencial y cómo ve el mundo?

Imagina una silla de ruedas manual o una aspiradora Roomba. Estos son **Robots de Tracción Diferencial**.
No tienen un volante para girar. En su lugar, tienen dos ruedas independientes (Izquierda y Derecha).
- Si ambas ruedas avanzan a la misma velocidad, el robot va en **línea recta**.
- Si la rueda izquierda va hacia atrás y la derecha hacia adelante, el robot **gira sobre su propio eje**.

Para "ver" el mundo, el robot de nuestro proyecto usa **Sensores Infrarrojos (IR)**. Emite luz invisible y mide cuánto tarda en rebotar. Si rebota muy rápido, significa que hay un obstáculo cerca. El robot tiene 8 de estos sensores distribuidos en círculo a su alrededor.""")

add_md("""---
## 2. El Problema Histórico: El cuello de botella de la IA Clásica

Hace décadas, los científicos programaban robots usando el paradigma **SPA (Sense-Plan-Act)**:
1. **Sense (Sentir):** Leer todos los sensores y crear un mapa 3D perfecto del entorno.
2. **Plan (Planear):** Usar algoritmos matemáticos complejos para dibujar la ruta perfecta.
3. **Act (Actuar):** Enviar comandos a los motores.

**El Problema:** La fase de "Planear" requería demasiados cálculos. Si una persona se atravesaba de repente, el robot seguía "pensando" en su ruta antigua y terminaba chocando. Era muy lento y propenso a fallar en entornos dinámicos.""")

add_md("""---
## 3. La Revolución: Arquitectura de Subsunción (Rodney Brooks)

En 1986, un científico del MIT llamado Rodney Brooks observó a los insectos. Las moscas no hacen mapas 3D mentales de la habitación; simplemente tienen "reflejos" muy rápidos conectados directamente a sus músculos.

Inventó la **Arquitectura de Subsunción**:
El robot se divide en "Capas de comportamiento" paralelas.
- Las capas más bajas hacen tareas básicas (como evadir un golpe).
- Las capas altas hacen tareas complejas (como ir a una puerta).
- **La magia:** Si una capa inferior detecta peligro, tiene permiso de **silenciar (subsumir)** a la capa superior y tomar control total de los motores.

Ejecuta la celda de abajo para ver la diferencia visual:""")

add_code("""dot_subsumption = '''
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
display(Source(dot_subsumption))""")

add_md("""---
## 4. Nuestra Solución: IA + Instintos Reactivos

En nuestro proyecto, hemos llevado esta idea un paso más allá. Hemos creado un robot híbrido que combina la velocidad de la Subsunción con la inteligencia de una **Red Neuronal (Machine Learning)**.

Nuestra solución tiene 4 capas organizadas de mayor a menor prioridad:

1. **Capa 4 (Máxima Prioridad) - El Antitrabazón (`L3_escape`):** 
   El robot tiene memoria. Si nota que lleva 200 pasos en el mismo pedazo de suelo (está atrapado en un laberinto en U), esta capa toma el control, ignora todo y lo obliga a girar a ciegas para desatascarse.
   
2. **Capa 3 - El Reflejo de Supervivencia (`L2_avoid`):**
   Si un sensor detecta algo inminente a menos de 11 centímetros (un muro de frente), esta capa frena en seco y gira. Es pura matemática reactiva, diseñada para que el robot *nunca* choque.

3. **Capa 2 - La Inteligencia Artificial (`L1_wall`):**
   Aquí usamos un **Perceptrón Multicapa** (una red neuronal pre-entrenada). El modelo aprendió que, si ve una pared a su izquierda, debe conducir suavemente en paralelo a ella. Hace que el movimiento sea elegante y perfecto, algo que la matemática pura haría rebotar torpemente.

4. **Capa 1 (Base) - Ir a la meta (`L0_goal`):**
   Si no hay peligro, no hay paredes cerca, y no está atrapado, el robot simplemente avanza hacia su meta final en línea recta.

Ejecuta la siguiente celda para visualizar cómo fluye la toma de decisiones en el código:""")

add_code("""dot_project = '''
digraph Project_Architecture {
    rankdir=TB;
    node [fontname="Helvetica", shape=box, style=filled, fillcolor=white, color="#333333", penwidth=2];
    
    Sensores [label="Cámaras / Sensores IR", shape=oval, fillcolor="#e1bee7"];
    Motores [label="Ruedas del Robot", shape=oval, fillcolor="#e1bee7"];
    
    L3 [label="Capa 4 (Antitrabazón)\\nPrioridad Absoluta", fillcolor="#ffcdd2", shape=component];
    L2 [label="Capa 3 (Reflejo de Evasión)\\n¡Frena, hay un muro!", fillcolor="#ffe0b2", shape=component];
    L1 [label="Capa 2 (Red Neuronal IA)\\nSigue la pared con elegancia", fillcolor="#fff9c4", shape=component];
    L0 [label="Capa 1 (Ir a la meta)\\nCamino despejado", fillcolor="#c8e6c9", shape=component];
    
    Sensores -> L3;
    Sensores -> L2;
    Sensores -> L1;
    Sensores -> L0;
    
    L3 -> Motores [color="#d32f2f", penwidth=3, label=" Actúa"];
    L2 -> Motores [color="#f57c00", penwidth=2];
    L1 -> Motores [color="#fbc02d", penwidth=2];
    L0 -> Motores [color="#388e3c", penwidth=2];
    
    L3 -> L2 [style=dashed, color=red, label=" Subsume"];
    L2 -> L1 [style=dashed, color=red, label=" Subsume"];
    L1 -> L0 [style=dashed, color=red, label=" Subsume"];
}
'''
display(Source(dot_project))""")

add_md("""### Conclusión: ¿Por qué no usar solo Inteligencia Artificial para todo?
Las Redes Neuronales son asombrosas, pero tienen un problema crítico: Si ven algo para lo que no fueron entrenadas (por ejemplo, una esquina de un ángulo extraño), colapsan y chocan.

Al meter a la IA dentro de una **Capa Intermedia (Capa 2)** de nuestra Arquitectura de Subsunción, obtenemos lo mejor de ambos mundos:
- Usamos la **Capa 2 (IA)** para navegar con elegancia y suavidad.
- Pero si la IA se equivoca y está a punto de estrellar al robot, la **Capa 3 (Reflejo Reactivo)** interviene instantáneamente, *subsume* a la IA y salva al robot de la colisión.""")

with open("/Users/will/Documents/stuff/uniandes-2026/MAIA/Robotics/Intro_Conceptos_Robotica.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print("Intro Notebook generated successfully.")
