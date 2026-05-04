import os, json

OUTPUT_DIR = "Tutoriales_Avanzados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def init_nb():
    return {"cells":[],"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},"nbformat":4,"nbformat_minor":4}

def add_md(nb, text):
    lines = text.split('\n')
    src = [l+"\n" for l in lines[:-1]]
    if lines: src.append(lines[-1])
    nb["cells"].append({"cell_type":"markdown","metadata":{},"source":src})

def add_code(nb, text):
    lines = text.split('\n')
    src = [l+"\n" for l in lines[:-1]]
    if lines: src.append(lines[-1])
    nb["cells"].append({"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":src})

def save(nb, name):
    p = os.path.join(OUTPUT_DIR, name)
    with open(p,'w',encoding='utf-8') as f: json.dump(nb,f,indent=1,ensure_ascii=False)
    print(f"OK: {p}")

# ===== NB1 =====
nb1 = init_nb()
add_md(nb1, """# Módulo 1: Percepción y Localización Robótica
*(Basado en el Capítulo 26.4 de Russell & Norvig)*

La percepción robótica consiste en estimar cantidades relevantes del estado del mundo a partir de datos de sensores ruidosos. El robot mantiene un **Belief State** (Estado de Creencia) probabilístico.

## 1.1 Filtro de Kalman (Predicción + Actualización)
El Filtro de Kalman modela la posición del robot como una Gaussiana ($\\mu$, $\\sigma^2$). En cada paso:
1. **Predicción:** La incertidumbre crece (el robot se mueve a ciegas).
2. **Actualización:** El sensor corrige la creencia multiplicando dos Gaussianas.""")

add_code(nb1, """import numpy as np
import matplotlib.pyplot as plt

# --- FILTRO DE KALMAN 1D: CICLO COMPLETO ---
mu = 0.0       # Creencia inicial: "Creo que estoy en X=0"
var = 10.0     # Incertidumbre inicial alta (no sé dónde estoy)

# Simulamos 10 pasos donde el robot se mueve +1 unidad por paso
# y un sensor GPS ruidoso le dice dónde está
movimiento_real = 1.0
ruido_movimiento = 0.5   # Incertidumbre del motor
ruido_sensor = 2.0       # Incertidumbre del GPS

historial_mu = [mu]
historial_var = [var]

for t in range(10):
    # 1. PREDICCIÓN (el robot se mueve pero pierde certeza)
    mu = mu + movimiento_real           # Avanza la media
    var = var + ruido_movimiento        # La varianza CRECE (más incertidumbre)
    
    # 2. MEDICIÓN del sensor (simulada con ruido)
    posicion_real = (t + 1) * movimiento_real
    medicion_sensor = posicion_real + np.random.normal(0, ruido_sensor)
    
    # 3. ACTUALIZACIÓN de Kalman (multiplicación de dos Gaussianas)
    # La nueva media es el promedio ponderado por la certeza de cada fuente
    K = var / (var + ruido_sensor**2)   # Ganancia de Kalman (0 a 1)
    mu = mu + K * (medicion_sensor - mu)
    var = (1 - K) * var                 # La varianza DECRECE (más certeza)
    
    historial_mu.append(mu)
    historial_var.append(var)

# --- VISUALIZACIÓN ---
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
pasos = range(len(historial_mu))
real = [i * movimiento_real for i in pasos]

ax1.plot(pasos, real, 'g--', label='Posición Real', linewidth=2)
ax1.plot(pasos, historial_mu, 'b-o', label='Creencia del Robot (μ)', markersize=4)
ax1.fill_between(pasos,
    [m - 2*np.sqrt(v) for m, v in zip(historial_mu, historial_var)],
    [m + 2*np.sqrt(v) for m, v in zip(historial_mu, historial_var)],
    alpha=0.2, color='blue', label='Incertidumbre (±2σ)')
ax1.set_title('Filtro de Kalman: Posición Estimada vs Real')
ax1.legend(); ax1.grid(True); ax1.set_ylabel('Posición X')

ax2.plot(pasos, historial_var, 'r-o', markersize=4)
ax2.set_title('Evolución de la Incertidumbre (Varianza)')
ax2.set_xlabel('Paso de Tiempo'); ax2.set_ylabel('Varianza (σ²)')
ax2.grid(True)
plt.tight_layout(); plt.show()""")

add_md(nb1, """## 1.2 Localización de Monte Carlo (MCL / Filtro de Partículas)
Para entornos no-lineales donde Kalman falla, usamos cientos de "partículas" (hipótesis de posición). Cada partícula se pesa según qué tan bien explica la lectura del sensor.""")

add_code(nb1, """# --- FILTRO DE PARTÍCULAS CON 200 HIPÓTESIS ---
np.random.seed(42)
num_particulas = 200
posicion_real_robot = 30.0  # El robot está realmente en X=30

# 1. Inicializamos partículas uniformemente en el espacio [0, 100]
particulas = np.random.uniform(0, 100, num_particulas)

# 2. El sensor dice: "Hay una pared a 30 unidades a mi izquierda" (pared en X=0)
lectura_sensor = 30.0

# 3. Calculamos pesos: ¿qué tan bien explica cada partícula la lectura?
pesos = np.exp(-0.5 * ((particulas - lectura_sensor) / 5.0)**2)
pesos /= pesos.sum()

# 4. Resampling: Eliminamos partículas improbables y clonamos las buenas
indices = np.random.choice(num_particulas, size=num_particulas, p=pesos)
particulas_nuevas = particulas[indices] + np.random.normal(0, 1.0, num_particulas)

# --- VISUALIZACIÓN ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 4))

ax1.hist(particulas, bins=30, alpha=0.7, color='gray', edgecolor='black')
ax1.axvline(posicion_real_robot, color='red', linewidth=2, label=f'Posición Real = {posicion_real_robot}')
ax1.set_title('ANTES: Partículas Dispersas (No sé dónde estoy)')
ax1.legend(); ax1.set_xlabel('Posición X'); ax1.set_ylabel('Cantidad de Partículas')

ax2.hist(particulas_nuevas, bins=30, alpha=0.7, color='steelblue', edgecolor='black')
ax2.axvline(posicion_real_robot, color='red', linewidth=2, label=f'Posición Real = {posicion_real_robot}')
ax2.set_title('DESPUÉS: Partículas Convergieron (¡Ahora sí sé!)')
ax2.legend(); ax2.set_xlabel('Posición X')
plt.tight_layout(); plt.show()""")

add_md(nb1, """### 🔗 ¿Dónde se usa esto en TU proyecto?
En tu entregable, la clase `ProxSensor_c.scanFor()` implementa una versión simplificada de percepción: en vez de usar un filtro probabilístico, hace **raycasting determinístico** con `atan2`. El `Map_c` (mapa de visitas) actúa como una forma primitiva de memoria espacial similar al grid de un filtro de partículas.""")

save(nb1, "NB1_Percepcion_Localizacion.ipynb")
print("NB1 done")
