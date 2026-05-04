import os, json
OUTPUT_DIR = "Tutoriales_Avanzados"

def init_nb():
    return {"cells":[],"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},"nbformat":4,"nbformat_minor":4}
def add_md(nb, text):
    lines = text.split('\n'); src = [l+"\n" for l in lines[:-1]]
    if lines: src.append(lines[-1])
    nb["cells"].append({"cell_type":"markdown","metadata":{},"source":src})
def add_code(nb, text):
    lines = text.split('\n'); src = [l+"\n" for l in lines[:-1]]
    if lines: src.append(lines[-1])
    nb["cells"].append({"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":src})
def save(nb, name):
    p = os.path.join(OUTPUT_DIR, name)
    with open(p,'w',encoding='utf-8') as f: json.dump(nb,f,indent=1,ensure_ascii=False)
    print(f"OK: {p}")

nb2 = init_nb()
add_md(nb2, """# Módulo 2: Planeamiento de Movimiento (Motion Planning)
*(Basado en el Capítulo 26.5 de Russell & Norvig)*

## 2.1 Espacio de Configuración (C-Space) y Suma de Minkowski
El robot físico tiene forma y tamaño. Planificar con esa forma es computacionalmente caro. La solución es **encoger el robot a un punto** y **inflar los obstáculos** por el radio del robot.""")

add_code(nb2, """import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# --- VISUALIZACIÓN: WORKSPACE vs C-SPACE ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
radio_robot = 3.0

# Obstáculos reales del mundo físico (Workspace)
obstaculos = [(15, 15, 4), (35, 25, 5), (25, 40, 3)]  # (x, y, radio)

# --- WORKSPACE (Mundo Real) ---
ax1.set_title('WORKSPACE (Mundo Real)', fontsize=14, fontweight='bold')
ax1.set_xlim(0, 50); ax1.set_ylim(0, 50); ax1.set_aspect('equal')
ax1.grid(True, alpha=0.3)

# Dibujamos el robot con su tamaño real
robot_ws = plt.Circle((5, 5), radio_robot, color='blue', alpha=0.7, label=f'Robot (r={radio_robot})')
ax1.add_patch(robot_ws)
ax1.plot(45, 45, 'r*', markersize=15, label='Meta')

for ox, oy, r in obstaculos:
    obs = plt.Circle((ox, oy), r, color='gray', alpha=0.6)
    ax1.add_patch(obs)
ax1.legend(loc='upper left')

# --- C-SPACE (Espacio de Configuración) ---
ax2.set_title('C-SPACE (Robot = Punto, Obstáculos Inflados)', fontsize=14, fontweight='bold')
ax2.set_xlim(0, 50); ax2.set_ylim(0, 50); ax2.set_aspect('equal')
ax2.grid(True, alpha=0.3)

# El robot ahora es solo un punto
ax2.plot(5, 5, 'bo', markersize=8, label='Robot (punto)')
ax2.plot(45, 45, 'r*', markersize=15, label='Meta')

for ox, oy, r in obstaculos:
    # Obstáculo original (gris claro)
    obs_orig = plt.Circle((ox, oy), r, color='gray', alpha=0.2, linestyle='--')
    ax2.add_patch(obs_orig)
    # Obstáculo INFLADO por el radio del robot (rojo)
    obs_inflado = plt.Circle((ox, oy), r + radio_robot, color='red', alpha=0.15, 
                              edgecolor='red', linewidth=2, label='Inflado' if ox==15 else '')
    ax2.add_patch(obs_inflado)
ax2.legend(loc='upper left')
plt.tight_layout(); plt.show()

print("Si el PUNTO no toca las zonas rojas, el ROBOT FÍSICO tampoco chocará.")""")

add_md(nb2, """## 2.2 RRT (Rapidly-exploring Random Trees)
El espacio continuo 2D es infinito. No podemos evaluar cada punto. Los RRT lanzan puntos **aleatorios** y hacen crecer un árbol desde el inicio hasta la meta.""")

add_code(nb2, """# --- RRT INTERACTIVO CON VISUALIZACIÓN ---
np.random.seed(7)
inicio = np.array([5.0, 5.0])
meta = np.array([45.0, 45.0])
paso_max = 5.0

# Obstáculos circulares en el C-Space (ya inflados)
obs_cspace = [(15, 15, 7), (35, 25, 8), (25, 40, 6)]

def colisiona(punto):
    for ox, oy, r in obs_cspace:
        if np.sqrt((punto[0]-ox)**2 + (punto[1]-oy)**2) < r:
            return True
    return False

# Construimos el árbol
nodos = [inicio]
padres = [-1]  # índice del padre de cada nodo

for i in range(300):
    # 1. Muestrear punto aleatorio (con 10% de probabilidad, apuntar a la meta)
    if np.random.rand() < 0.1:
        p_rand = meta
    else:
        p_rand = np.random.uniform(0, 50, 2)
    
    # 2. Encontrar el nodo más cercano en el árbol
    distancias = [np.linalg.norm(p_rand - n) for n in nodos]
    idx_cercano = np.argmin(distancias)
    n_cercano = nodos[idx_cercano]
    
    # 3. Dar un paso hacia el punto aleatorio
    direccion = p_rand - n_cercano
    dist = np.linalg.norm(direccion)
    if dist > 0:
        nuevo = n_cercano + (direccion / dist) * min(paso_max, dist)
        
        # 4. Verificar colisión
        if not colisiona(nuevo) and 0 < nuevo[0] < 50 and 0 < nuevo[1] < 50:
            nodos.append(nuevo)
            padres.append(idx_cercano)
            
            # ¿Llegamos a la meta?
            if np.linalg.norm(nuevo - meta) < paso_max:
                nodos.append(meta)
                padres.append(len(nodos)-2)
                break

# --- VISUALIZACIÓN ---
fig, ax = plt.subplots(figsize=(8, 8))
ax.set_xlim(0, 50); ax.set_ylim(0, 50); ax.set_aspect('equal')
ax.set_title('RRT: Árbol de Exploración Rápida', fontsize=14, fontweight='bold')

for ox, oy, r in obs_cspace:
    ax.add_patch(plt.Circle((ox, oy), r, color='red', alpha=0.2))

# Dibujar ramas del árbol
for i in range(1, len(nodos)):
    p = nodos[padres[i]]
    n = nodos[i]
    ax.plot([p[0], n[0]], [p[1], n[1]], 'g-', alpha=0.3, linewidth=0.5)

ax.plot(*inicio, 'bs', markersize=12, label='Inicio')
ax.plot(*meta, 'r*', markersize=15, label='Meta')
ax.legend(); ax.grid(True, alpha=0.3)
plt.show()
print(f"Nodos generados: {len(nodos)}")""")

add_md(nb2, """### 🔗 ¿Dónde se usa esto en TU proyecto?
Tu entregable no usa RRT porque tu robot es **reactivo** (no planifica). Sin embargo, la función `crear_paredes_v2()` usa **interpolación lineal (LERP)** para generar los obstáculos de forma procedural, un concepto relacionado con la generación de mapas del C-Space.""")

save(nb2, "NB2_Planeamiento_Movimiento.ipynb")
print("NB2 done")
