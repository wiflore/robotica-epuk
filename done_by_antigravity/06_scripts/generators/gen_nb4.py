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

nb4 = init_nb()
add_md(nb4, """# Módulo 4: Reinforcement Learning, Sim-to-Real e Interacción Humano-Robot
*(Basado en los Capítulos 26.7 y 26.8 de Russell & Norvig)*

## 4.1 Domain Randomization (Aleatorización de Dominio)
Entrenar en un simulador perfecto produce robots que fracasan en la realidad ("Reality Gap"). La solución es **inyectar caos controlado** durante el entrenamiento para que la red neuronal se vuelva robusta.""")

add_code(nb4, """import numpy as np
import matplotlib.pyplot as plt

# --- DOMAIN RANDOMIZATION: SIMULACIÓN ---
np.random.seed(42)
num_episodios = 50

# Simulamos un robot que debe aprender a avanzar 10 metros
meta_distancia = 10.0

# --- ENTRENAMIENTO SIN RANDOMIZATION (Simulador Perfecto) ---
resultados_perfecto = []
for _ in range(num_episodios):
    friccion = 0.5  # Siempre la misma fricción
    ruido_motor = 0.0  # Motor perfecto
    distancia = meta_distancia * friccion + ruido_motor
    resultados_perfecto.append(distancia)

# --- ENTRENAMIENTO CON DOMAIN RANDOMIZATION ---
resultados_random = []
for _ in range(num_episodios):
    friccion = np.random.uniform(0.2, 0.8)  # Fricción aleatoria cada episodio
    ruido_motor = np.random.normal(0, 0.5)  # Motor ruidoso
    distancia = meta_distancia * friccion + ruido_motor
    resultados_random.append(distancia)

# --- DEPLOY EN MUNDO REAL (fricción = 0.45, motor ruidoso) ---
friccion_real = 0.45
resultados_real = [meta_distancia * friccion_real + np.random.normal(0, 0.3) for _ in range(num_episodios)]

fig, axes = plt.subplots(1, 3, figsize=(15, 4))

axes[0].hist(resultados_perfecto, bins=15, color='skyblue', edgecolor='black')
axes[0].axvline(np.mean(resultados_real), color='red', linewidth=2, linestyle='--', label='Realidad')
axes[0].set_title('Sin Randomization\\n(Sobreajustado al Simulador)', fontweight='bold')
axes[0].legend()

axes[1].hist(resultados_random, bins=15, color='orange', edgecolor='black')
axes[1].axvline(np.mean(resultados_real), color='red', linewidth=2, linestyle='--', label='Realidad')
axes[1].set_title('Con Domain Randomization\\n(Distribución Amplia)', fontweight='bold')
axes[1].legend()

axes[2].hist(resultados_real, bins=15, color='lightgreen', edgecolor='black')
axes[2].set_title('Mundo Real\\n(Ground Truth)', fontweight='bold')

for ax in axes:
    ax.set_xlabel('Distancia Recorrida'); ax.set_ylabel('Frecuencia')
plt.tight_layout(); plt.show()

print("El modelo entrenado CON randomization cubre mejor la distribución del mundo real.")""")

add_md(nb4, """## 4.2 Clonación de Comportamiento (Imitation Learning)
En vez de diseñar una función de recompensa complicada, el humano le muestra al robot cómo actuar. El robot recopila pares `(Estado → Acción)` y usa Aprendizaje Supervisado para clonar la política humana.""")

add_code(nb4, """from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# --- DATASET DE DEMOSTRACIONES HUMANAS ---
np.random.seed(42)
n_demos = 200

# Generamos estados: [Sensor_Izquierdo, Sensor_Derecho] (0=pared, 30=libre)
estados = np.random.uniform(0, 30, (n_demos, 2))

# El humano decide: 0=Recto, 1=Girar Derecha, 2=Girar Izquierda
acciones = []
for s_izq, s_der in estados:
    if s_izq < 10 and s_der < 10:     # Paredes en ambos lados
        acciones.append(0)              # Avanzar recto (no hay opción)
    elif s_izq < 10:                   # Pared a la izquierda
        acciones.append(1)              # Girar derecha (escapar)
    elif s_der < 10:                   # Pared a la derecha
        acciones.append(2)              # Girar izquierda (escapar)
    else:
        acciones.append(0)              # Camino libre, avanzar recto
acciones = np.array(acciones)

# --- ENTRENAMIENTO ---
X_train, X_test, y_train, y_test = train_test_split(estados, acciones, test_size=0.3)

modelo = KNeighborsClassifier(n_neighbors=3)
modelo.fit(X_train, y_train)

accuracy = accuracy_score(y_test, modelo.predict(X_test))
print(f"Precisión del Clon: {accuracy*100:.1f}%")

# --- VISUALIZACIÓN DE LAS REGIONES DE DECISIÓN ---
fig, ax = plt.subplots(figsize=(8, 7))
xx, yy = np.meshgrid(np.linspace(0, 30, 200), np.linspace(0, 30, 200))
Z = modelo.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)

colores = ['#2196F3', '#FF9800', '#4CAF50']
ax.contourf(xx, yy, Z, alpha=0.3, levels=[-0.5, 0.5, 1.5, 2.5], colors=colores)

for accion, nombre, color in [(0,'Recto','blue'), (1,'Derecha','orange'), (2,'Izquierda','green')]:
    mask = acciones == accion
    ax.scatter(estados[mask, 0], estados[mask, 1], c=color, s=15, alpha=0.6, label=nombre)

ax.set_xlabel('Sensor Izquierdo (cm)', fontsize=12)
ax.set_ylabel('Sensor Derecho (cm)', fontsize=12)
ax.set_title('Regiones de Decisión del Clon (Imitation Learning)', fontsize=14, fontweight='bold')
ax.legend(fontsize=11); ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.show()""")

add_md(nb4, """## 4.3 Reward Shaping vs Función de Recompensa Escasa
En Reinforcement Learning, la función de recompensa define TODO el comportamiento. Una recompensa **escasa** (solo +1 al llegar a la meta) hace que el robot no aprenda nada durante miles de episodios. El **Reward Shaping** añade señales intermedias.""")

add_code(nb4, """# --- COMPARACIÓN: RECOMPENSA ESCASA vs SHAPED ---
pasos = 100
posiciones_escasa = [0.0]
posiciones_shaped = [0.0]
meta_rl = 50.0

# Agente con recompensa ESCASA: Solo recibe +1 si llega exactamente a la meta
# Como no sabe nada, se mueve al azar
pos = 0.0
for _ in range(pasos):
    accion = np.random.choice([-1, 0, 1])  # Izquierda, quieto, derecha
    pos += accion
    posiciones_escasa.append(pos)

# Agente con REWARD SHAPING: Recibe una señal proporcional a qué tan cerca está
pos = 0.0
for _ in range(pasos):
    # El agente "siente" que acercarse a la meta es bueno
    recompensa_izq = -(abs((pos - 1) - meta_rl))
    recompensa_der = -(abs((pos + 1) - meta_rl))
    
    if recompensa_der > recompensa_izq:
        pos += 1
    else:
        pos -= 1
    posiciones_shaped.append(pos)

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(posiciones_escasa, 'r-', alpha=0.6, label='Recompensa Escasa (Camina al Azar)')
ax.plot(posiciones_shaped, 'g-', linewidth=2, label='Reward Shaping (Señal Gradual)')
ax.axhline(meta_rl, color='black', linestyle='--', label=f'Meta = {meta_rl}')
ax.set_title('Efecto del Reward Shaping en el Aprendizaje', fontsize=14, fontweight='bold')
ax.legend(); ax.grid(True); ax.set_xlabel('Paso'); ax.set_ylabel('Posición')
plt.tight_layout(); plt.show()""")

add_md(nb4, """### 🔗 ¿Dónde se usa esto en TU proyecto?
- Tu `updateScore()` implementa una forma simple de **Reward Shaping**: da +100 si llega a la meta y -5 por colisión.
- Tu `_MODEL` (Perceptrón) fue entrenado offline con **Clonación de Comportamiento** usando datos de un controlador reactivo previo.
- La **estandarización Z-Score** (`_SCALER`) en tu pipeline es análoga al Domain Randomization: permite que el modelo funcione en escenarios con diferentes rangos de sensores.""")

save(nb4, "NB4_Aprendizaje_e_Interaccion.ipynb")
print("NB4 done")
