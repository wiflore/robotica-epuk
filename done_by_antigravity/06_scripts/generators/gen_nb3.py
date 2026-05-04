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

nb3 = init_nb()
add_md(nb3, """# Módulo 3: Control de Trayectoria y Optimización
*(Basado en el Capítulo 26.5.3 - 26.5.4 de Russell & Norvig)*

## 3.1 Controlador PID (Proporcional, Integral, Derivativo)
Un controlador PID ajusta la señal de control basándose en tres términos:
- **P (Proporcional):** Fuerza proporcional al error. Más lejos = más fuerza.
- **I (Integral):** Acumula errores pasados. Corrige si el robot se "queda corto".
- **D (Derivativo):** Anticipa el futuro. Frena si el error decrece rápido (evita Overshoot).

**Instrucciones:** Cambia `Kp`, `Ki`, `Kd` y observa cómo cambia la curva.""")

add_code(nb3, """import numpy as np
import matplotlib.pyplot as plt

# --- PARÁMETROS QUE PUEDES CAMBIAR ---
meta = 100.0
Kp = 0.15    # Prueba: 0.05 (lento), 0.3 (agresivo con overshoot)
Ki = 0.001   # Prueba: 0.0 (sin corrección), 0.01 (corrige sesgo)
Kd = 0.08    # Prueba: 0.0 (sin freno), 0.2 (freno fuerte)
# ------------------------------------

posicion = 0.0
error_previo = 0.0
integral = 0.0

hist_pos = [posicion]
hist_error = [meta - posicion]
hist_P = []; hist_I = []; hist_D = []

for t in range(60):
    error = meta - posicion
    
    P = Kp * error
    integral += error
    I = Ki * integral
    derivada = error - error_previo
    D = Kd * derivada
    
    fuerza = P + I + D
    posicion += fuerza
    error_previo = error
    
    hist_pos.append(posicion)
    hist_error.append(error)
    hist_P.append(P); hist_I.append(I); hist_D.append(D)

# --- VISUALIZACIÓN ---
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

ax1.plot(hist_pos, 'b-', linewidth=2, label='Posición del Robot')
ax1.axhline(y=meta, color='r', linestyle='--', linewidth=2, label=f'Meta = {meta}')
ax1.fill_between(range(len(hist_pos)), meta*0.98, meta*1.02, alpha=0.1, color='green', label='Zona de Tolerancia ±2%')
ax1.set_title(f'Respuesta PID (Kp={Kp}, Ki={Ki}, Kd={Kd})', fontsize=14, fontweight='bold')
ax1.legend(); ax1.grid(True); ax1.set_ylabel('Posición')

ax2.plot(hist_P, label='P (Proporcional)', alpha=0.7)
ax2.plot(hist_I, label='I (Integral)', alpha=0.7)
ax2.plot(hist_D, label='D (Derivativo)', alpha=0.7)
ax2.set_title('Contribución de Cada Término del PID')
ax2.legend(); ax2.grid(True); ax2.set_xlabel('Paso de Tiempo'); ax2.set_ylabel('Magnitud')
plt.tight_layout(); plt.show()""")

add_md(nb3, """## 3.2 Comparación: Solo P vs PID Completo
Para entender por qué el Control **solo Proporcional** (el que usa tu proyecto) a veces oscila, vamos a compararlo con un PID completo.""")

add_code(nb3, """# --- COMPARACIÓN: P vs PD vs PID ---
configs = [
    ("Solo P (Tu Proyecto)", 0.15, 0.0, 0.0, 'red'),
    ("P + D", 0.15, 0.0, 0.08, 'orange'),
    ("PID Completo", 0.15, 0.001, 0.08, 'green'),
]

fig, ax = plt.subplots(figsize=(12, 5))
ax.axhline(y=100, color='black', linestyle='--', alpha=0.5, label='Meta')

for nombre, kp, ki, kd, color in configs:
    pos = 0.0; err_prev = 0.0; integ = 0.0; hist = [0.0]
    for _ in range(60):
        err = 100 - pos
        P = kp * err; integ += err; I = ki * integ
        D = kd * (err - err_prev); err_prev = err
        pos += P + I + D; hist.append(pos)
    ax.plot(hist, color=color, linewidth=2, label=nombre)

ax.set_title('¿Por qué tu proyecto oscila? Control P vs PID', fontsize=14, fontweight='bold')
ax.legend(fontsize=11); ax.grid(True); ax.set_xlabel('Paso'); ax.set_ylabel('Posición')
plt.tight_layout(); plt.show()""")

add_md(nb3, """## 3.3 LQR (Linear Quadratic Regulator) - Control Óptimo
A diferencia del PID (sintonizado a mano), LQR calcula **automáticamente** la ganancia óptima minimizando una función de costo:

$$J = \\sum (Q \\cdot x^2 + R \\cdot u^2)$$

- $Q$ grande = "Me importa mucho llegar rápido" (más agresivo)
- $R$ grande = "Me importa mucho no gastar energía" (más suave)""")

add_code(nb3, """# --- LQR SIMPLIFICADO EN 1D ---
# Sistema: x_{t+1} = A*x_t + B*u_t
A = 1.0   # Dinámica del sistema (posición se mantiene)
B = 1.0   # Efecto del control (el motor mueve directamente)

# --- PARÁMETROS QUE PUEDES CAMBIAR ---
Q = 1.0   # Penalización por estar lejos de la meta (Prueba: 0.1, 1.0, 10.0)
R = 0.1   # Penalización por usar mucha energía (Prueba: 0.01, 0.1, 1.0)
# ------------------------------------

# Resolvemos la ecuación de Riccati (simplificada para 1D)
# P = Q + A² * P - (A*B*P)² / (R + B²*P)
P_riccati = Q
for _ in range(100):  # Iteramos hasta convergencia
    P_riccati = Q + A**2 * P_riccati - (A * B * P_riccati)**2 / (R + B**2 * P_riccati)

# Ganancia óptima de Kalman
K_lqr = (A * B * P_riccati) / (R + B**2 * P_riccati)

print(f"=== LQR RESUELTO ===")
print(f"Q={Q}, R={R}")
print(f"Ganancia Óptima K = {K_lqr:.4f}")
print(f"(Comparado con tu Kp manual = 0.15)")

# Simulamos con la ganancia LQR
pos = 0.0; hist_lqr = [0.0]
for _ in range(40):
    error = 100 - pos
    u = K_lqr * error  # Control óptimo
    pos += u; hist_lqr.append(pos)

# Comparamos con P manual
pos2 = 0.0; hist_p = [0.0]
for _ in range(40):
    pos2 += 0.15 * (100 - pos2); hist_p.append(pos2)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(hist_lqr, 'g-', linewidth=2, label=f'LQR (K={K_lqr:.3f})')
ax.plot(hist_p, 'r--', linewidth=2, label='P Manual (K=0.15)')
ax.axhline(100, color='black', linestyle=':', alpha=0.5)
ax.set_title(f'LQR Óptimo vs Control P Manual (Q={Q}, R={R})', fontweight='bold')
ax.legend(); ax.grid(True); ax.set_xlabel('Paso'); ax.set_ylabel('Posición')
plt.tight_layout(); plt.show()""")

add_md(nb3, """### 🔗 ¿Dónde se usa esto en TU proyecto?
Tu `Controller_c._layer_L0_goal()` implementa un **Control Proporcional puro (P)**:
```python
turn = self.K_TURN_GOAL * np.clip(err, -np.pi/2, np.pi/2)
```
Esto es equivalente a usar `Kd = 0` y `Ki = 0`. Por eso, en ciertos escenarios, el robot puede oscilar ligeramente alrededor de la meta. Un PID completo o LQR lo eliminaría, pero añadiría complejidad.""")

save(nb3, "NB3_Control_de_Trayectoria.ipynb")
print("NB3 done")
