import json, base64, os

with open('Entrega_Pry_Parte1.ipynb', 'r') as f:
    nb = json.load(f)

# Load diagrams
diagrams = {}
for fname in os.listdir('diagrams'):
    if fname.endswith('.png'):
        with open(os.path.join('diagrams', fname), 'rb') as img:
            diagrams[fname] = base64.b64encode(img.read()).decode('utf-8')

def create_md_cell(text):
    lines = text.split('\n')
    src = [l+'\n' for l in lines[:-1]]
    if lines: src.append(lines[-1])
    return {"cell_type":"markdown","metadata":{},"source":src}

def create_img_cell(title, b64data, fname):
    return {
        "cell_type": "markdown", "metadata": {},
        "attachments": {fname: {"image/png": b64data}},
        "source": [f"### {title}\n", f"![{title}](attachment:{fname})\n"]
    }

# ---- COMMENT INJECTION MAP ----
# key = exact stripped content to match, value = comment to insert BEFORE that line
# We use a list of (match_substring, comment, mode) tuples
# mode: 'before' = insert comment line before, 'inline' = append comment on same line

SIMULATOR_COMMENTS = [
    # Obstacle_wall
    ("np.random.seed(42)", "before", "# [SEMILLA] Fija la aleatoriedad para reproducibilidad de resultados"),
    ("class Obstacle_wall:", "before", "# --- CLASE: Obstáculo tipo pared (posición fija pasada como argumento) ---"),
    ("self.radius = radius", "before", "    # Radio del círculo: Define el tamaño físico del obstáculo en cm"),
    ("rot_ang = rot * ((np.pi * 2) / max_obstacles)", "before", "    # [POLAR] Divide 360° (2π) entre N obstáculos → ángulo equidistante en anillo circular"),
    ("rand_dist = np.random.uniform(.35, .85) * (arena_size / 2)", "before", "    # [POLAR] Radio aleatorio: Entre 35%-85% del borde → evita el centro (donde nace el robot)"),
    ("class Obstacle_c:", "before", "# --- CLASE: Obstáculo circular con posición aleatoria o fija ---"),
    ("rand_dist = np.random.uniform(0.1, .7) * (arena_size/2)", "before", "    # [POLAR] Radio aleatorio: Entre 10%-70% del borde de la arena"),
    ("self.x = (arena_size/2) + rand_dist*np.cos(rot_ang)", "before", "      # [POLAR→CART] X = Centro_Arena + Radio × cos(θ)"),
    ("self.y = (arena_size/2) + rand_dist*np.sin(rot_ang)", "before", "      # [POLAR→CART] Y = Centro_Arena + Radio × sin(θ)"),
    # ProxSensor_c
    ("class ProxSensor_c:", "before", "# --- CLASE: Sensor de proximidad infrarrojo (Raycasting trigonométrico) ---"),
    ("theta = 0", "before", "  # Ángulo global del rayo del sensor (se actualiza cada frame)"),
    ("offset_angl = 0", "before", "  # Ángulo de montaje relativo al frente del robot (fijo, definido en el constructor)"),
    ("def __init__(self, offset_dist=5, offset_angl=0):", "before", "  # Constructor: offset_dist = distancia del sensor al centro del robot, offset_angl = ángulo de montaje"),
    ("def updateGlobalPosition(self, robot_x, robot_y, robot_theta ):", "before", "  # Recalcula la posición absoluta (X,Y) del sensor en el mapa tras cada movimiento del robot"),
    ("self.theta = self.offset_angl + robot_theta", "before", "    # Dirección del rayo = ángulo de montaje + rotación actual del robot"),
    ("sensor_x = (self.offset_dist*np.cos(self.theta))", "before", "    # [POLAR→CART] Posición local del sensor: X = Radio × cos(θ_global)"),
    ("sensor_y = (self.offset_dist*np.sin(self.theta))", "before", "    # [POLAR→CART] Posición local del sensor: Y = Radio × sin(θ_global)"),
    ("self.reading = -1", "before", "    # Resetea la lectura a -1 (\"sin lectura válida\") antes de cada escaneo"),
    ("distance = np.sqrt( ((obstruction.x - self.x)**2) + ((obstruction.y - self.y)**2) )", "before", "    # [PITÁGORAS] Distancia Euclidiana: d = √((Δx)² + (Δy)²)"),
    ("distance = distance - obstruction.radius", "before", "    # Restamos el radio: queremos la distancia al BORDE más cercano, no al centro"),
    ("if distance > self.max_range:", "before", "    # Si el obstáculo está más lejos que el alcance máximo del sensor (20cm), ignorar"),
    ("a2o = atan2( ( obstruction.y - self.y), (obstruction.x-self.x ))", "before", "    # [TRIGONOMETRÍA] atan2(Δy, Δx) = ángulo absoluto del obstáculo en [-π, π]"),
    ("angle_between = atan2( sin(self.theta-a2o),  cos(self.theta-a2o) )", "before", "    # [TRIGONOMETRÍA] Diferencia angular relativa usando atan2(sin,cos) — evita discontinuidad en ±180°"),
    ("angle_between = abs( angle_between )", "before", "    # Tomamos el valor absoluto: solo nos importa la magnitud, no la dirección"),
    ("if angle_between > np.pi/8:", "before", "    # [CONO DE VISIÓN] Si el obstáculo está fuera de ±22.5° (π/8 rad) del frente del sensor → ignorar"),
    # Robot_c
    ("class Robot_c:", "before", "# --- CLASE: Robot diferencial con 8 sensores IR y cinemática SO(2) ---"),
    ("def __init__(self, x=50,y=50,theta=np.pi, objetivo = [190,190,5]):", "before", "  # Constructor: posición inicial (x,y), orientación θ, y coordenadas de la meta [x, y, radio_aceptación]"),
    ("self.theta = np.pi/4# theta", "before", "    # Orientación inicial fija a 45° (π/4 radianes)"),
    ("self.stall = -1 # evaluar colisiones", "before", "    # Flag de colisión: -1 = libre, 1 = chocando con un obstáculo"),
    ("self.wheel_sep = self.radius*2 # Mismo tamaño de rueda a cada lado", "before", "    # Distancia entre ruedas = diámetro del robot (modelo diferencial simétrico)"),
    ("self.sensor_dirs = [5.986479", "before", "    # [HARDWARE] 8 ángulos de montaje de sensores IR distribuidos en radianes alrededor del cuerpo"),
    ("self.prox_sensors.append( ProxSensor_c(self.radius, self.sensor_dirs[i]) )", "before", "      # Crea cada sensor con: distancia_al_centro=radio_robot, ángulo=dirección_de_montaje"),
    ("r_matrix = [(vl/2)+(vr/2),0, (vr-vl)/self.wheel_sep]", "before", "    # [CINEMÁTICA LOCAL] Vector = [Avance_frontal, Deriva_lateral(0), Velocidad_angular]"),
    ("k_matrix = [", "before", "    # [CINEMÁTICA GLOBAL] Matriz de rotación SO(2) para proyectar el movimiento local al mapa 2D"),
    ("[ np.cos(self.theta),-np.sin(self.theta),0],", "before", "                # Fila 1: [cos(θ), -sin(θ)] → componente X global"),
    ("[ np.sin(self.theta), np.cos(self.theta),0],", "before", "                # Fila 2: [sin(θ),  cos(θ)] → componente Y global"),
    ("result_matrix = np.matmul( k_matrix, r_matrix)", "before", "    # [ÁLGEBRA LINEAL] Producto punto: Transforma vector local → desplazamiento global (Δx, Δy, Δθ)"),
    ("self.x += result_matrix[0]", "before", "    # Aplica el desplazamiento calculado a las coordenadas globales del robot"),
    ("self.theta += result_matrix[2]", "before", "    # Actualiza la orientación global del robot"),
    ("prox_sensor.updateGlobalPosition( self.x, self.y, self.theta )", "before", "      # Recalcula la posición de cada sensor tras el movimiento del robot"),
    # collisionCheck
    ("def collisionCheck(self, obstruction ):", "before", "  # [FÍSICA] Detecta y resuelve colisiones entre el robot y un obstáculo circular"),
    ("distance -= self.radius", "before", "    # Restamos el radio del ROBOT (distancia borde-a-borde)"),
    ("distance -= obstruction.radius", "before", "    # Restamos el radio del OBSTÁCULO (distancia borde-a-borde)"),
    ("angle = atan2( obstruction.y - self.y, obstruction.x - self.x)", "before", "      # [TRIGONOMETRÍA] Ángulo de la línea de colisión (normal de choque)"),
    ("self.x += distance * np.cos(angle)", "before", "      # [RESOLUCIÓN] Empuja al robot fuera del obstáculo a lo largo de la normal de colisión (eje X)"),
    ("self.y += distance * np.sin(angle)", "before", "      # [RESOLUCIÓN] Empuja al robot fuera del obstáculo a lo largo de la normal de colisión (eje Y)"),
    # updateScore
    ("def updateScore(self):", "before", "  # [REWARD] Función de recompensa: +100 si llega a la meta, -5 por cada colisión"),
    ("if abs(self.x -self.objetivo[0]) < self.objetivo[2] and abs(self.y -self.objetivo[1]) < self.objetivo[2]", "before", "        # [BOUNDING BOX] ¿El robot está dentro del radio de aceptación en X Y en Y simultáneamente?"),
    # crear_paredes_v2
    ("def crear_paredes_v2(trayectoria, num_puntos_por_segmento=50):", "before", "# --- FUNCIÓN: Genera paredes densas interpolando linealmente entre vértices ---"),
    ("p_inicio = np.array(trayectoria[i])", "before", "        # Convierte el vértice de inicio del segmento a un vector NumPy"),
    ("p_fin = np.array(trayectoria[i + 1])", "before", "        # Convierte el vértice final del segmento a un vector NumPy"),
    ("for t in np.linspace(0, 1, num_puntos_por_segmento, endpoint=False):", "before", "        # [INTERPOLACIÓN] np.linspace genera N valores uniformes entre 0 y 1 (parámetro t)"),
    ("punto_intermedio = p_inicio + t * (p_fin - p_inicio)", "before", "            # [LERP] Interpolación Lineal: P(t) = A + t×(B-A). Traza una línea densa de mini-obstáculos"),
]

CONTROLLER_COMMENTS = [
    ("_MODEL  = joblib.load", "before", "    # [ML] Carga el modelo MLP (Perceptrón Multicapa) entrenado previamente con Scikit-Learn"),
    ("_SCALER = joblib.load", "before", "    # [ML] Carga el StandardScaler que aplica Z-Score para combatir el Domain Shift"),
    ("_MODEL, _SCALER, _PERCEPTRON_OK = None, None, False", "before", "    # Si los archivos no existen, desactiva el Perceptrón y usa solo las capas reactivas"),
    ("class Map_c:", "before", "# --- CLASE: Mapa de Memoria Espacial (Grid discreto para detectar bucles) ---"),
    ("def __init__(self, map_res=50, arena_size=200):", "before", "    # Constructor: Crea un grid de map_res × map_res celdas cubriendo el espacio de arena_size cm"),
    ("self.map_res = int(map_res)", "before", "        # Resolución del grid: Cantidad de celdas por eje (50 = grid de 50×50)"),
    ("self.scale   = arena_size / self.map_res", "before", "        # Factor de escala: Convierte coordenadas en cm → índice de celda del grid"),
    ("self.map     = np.zeros((self.map_res, self.map_res), dtype=int)", "before", "        # Matriz 2D inicializada en ceros: Cada celda cuenta cuántas veces fue visitada"),
    ("cx = int(np.clip(x_cm / self.scale, 0, self.map_res - 1))", "before", "        # [DISCRETIZACIÓN] Convierte coordenada X continua (cm) → índice de celda del grid (entero)"),
    ("cy = int(np.clip(y_cm / self.scale, 0, self.map_res - 1))", "before", "        # [DISCRETIZACIÓN] Convierte coordenada Y continua (cm) → índice de celda del grid (entero)"),
    ("x0, x1 = max(0, cx - win), min(self.map_res, cx + win + 1)", "before", "        # [VENTANA] Calcula los límites de una submatriz cuadrada centrada en la celda actual"),
    # Controller_c constants
    ("D_SAFE_FRONT  = 11.0", "before", "    # [UMBRAL] Distancia frontal mínima de seguridad en cm (por debajo → colisión inminente)"),
    ("K_TURN_GOAL   =  0.5", "before", "    # [GANANCIA] Constante proporcional Kp para el giro hacia la meta (Control P)"),
    ("K_TURN_WALL   =  0.5", "before", "    # [GANANCIA] Constante proporcional Kp para el seguimiento de pared"),
    ("LOOP_TH       = 200", "before", "    # [UMBRAL] Si la densidad de visitas en el grid supera este valor → robot atrapado en laberinto"),
    # _read_sensors
    ("raw = np.array([s.reading for s in robot.prox_sensors], dtype=float)", "before", "        # [LECTURA] Extrae las 8 lecturas de los sensores IR en un array NumPy"),
    ("raw = np.where((raw < 0) | ~np.isfinite(raw), self.MAX_SENSOR, raw)", "before", "        # [LIMPIEZA] Reemplaza lecturas inválidas (-1, NaN, Inf) por el valor máximo (camino libre)"),
    ("raw = np.clip(raw, 0.0, self.MAX_SENSOR)", "before", "        # [SATURACIÓN] Limita todos los valores al rango físico [0, MAX_SENSOR] cm"),
    # update internals
    ("self.map_visits.addAtXY(robot.x, robot.y)", "before", "        # [MEMORIA] Incrementa el contador de visitas en la celda del grid correspondiente"),
    ("wx = robot.x + d * np.cos(s.theta)", "before", "            # [PROYECCIÓN] Posición estimada del obstáculo detectado: X_robot + distancia × cos(θ_sensor)"),
    ("wy = robot.y + d * np.sin(s.theta)", "before", "            # [PROYECCIÓN] Posición estimada del obstáculo detectado: Y_robot + distancia × sin(θ_sensor)"),
    # _angle_to_goal
    ("err = np.arctan2(dy, dx) - robot.theta", "before", "        # [GEOMETRÍA] Error angular = ángulo_a_la_meta − orientación_actual_del_robot"),
    ("return (err + np.pi) % (2 * np.pi) - np.pi", "before", "        # [NORMALIZACIÓN] Truco módulo 2π: Fuerza el error al rango [-π, π] (camino angular más corto)"),
    # _wall_left
    ("x = _SCALER.transform(sensors.reshape(1, -1))", "before", "            # [Z-SCORE] Estandariza las lecturas: z = (x−μ)/σ para eliminar el Domain Shift"),
    ("pred = _MODEL.predict(x)[0]", "before", "            # [INFERENCIA] Forward pass del Perceptrón: Retorna la clase predicha (0=libre, 1=pared)"),
    # L0
    ("turn = self.K_TURN_GOAL * np.clip(err, -np.pi/2, np.pi/2)", "before", "        # [CONTROL P] Giro = Kp × error. np.clip limita a ±90° para evitar giros violentos"),
    ("return (float(np.clip(self.V_NOMINAL - turn, -1, 1)),", "before", "        # [MOTORES] Convierte (velocidad, giro) → (vl, vr) con saturación en [-1, 1]"),
    # L1
    ("turn  = self.K_TURN_WALL * np.clip(err / self.D_WALL_TARGET, -1, 1)", "before", "        # [CONTROL P] Giro proporcional al error de distancia normalizado por la distancia objetivo"),
    # L2 adaptive
    ("if   densidad >= 6: d_front, d_side = self.D_SAFE_FRONT*0.5,  self.D_SAFE_SIDE*0.5", "before", "        # [ADAPTATIVO] Entorno denso (≥6 sensores activos): Reducimos los umbrales al 50% para no paralizarnos"),
    ("self._avoid_dir = 1 if self._angle_to_goal(robot, objetivo) > 0 else -1", "before", "                # [HEURÍSTICA] Elige dirección de evasión según el lado donde está la meta"),
    # L3
    ("self._escape_dir  = -1 if self._angle_to_goal(robot, objetivo) > 0 else 1", "before", "            # [ESCAPE] Dirección de escape opuesta a la meta (para romper el bucle)"),
    ("self.map_visits.map[:] = 0", "before", "            # [RESET] Borra toda la memoria espacial tras escapar (empezar desde cero)"),
    ("return float(np.clip(-w, -1, 1)), float(np.clip(w, -1, 1))", "before", "        # [MOTORES] Giro sobre el propio eje: rueda izq = -w, rueda der = +w"),
    # update arbitration
    ("density = self.map_visits.density_around(robot.x, robot.y, win=self.LOOP_WIN)", "before", "        # [MAPA] Calcula la densidad de visitas en una ventana cuadrada alrededor del robot"),
]

def inject_comments(source_lines, comment_map):
    """For each line, check if any comment pattern matches and insert before it."""
    new_lines = []
    for line in source_lines:
        stripped = line.strip()
        for pattern, mode, comment in comment_map:
            if pattern in stripped and mode == "before":
                # Determine indentation from the current line
                indent = len(line) - len(line.lstrip())
                # Don't add duplicate comments
                if new_lines and comment.strip() in new_lines[-1]:
                    continue
                new_lines.append(" " * indent + comment + "\n")
                break
        new_lines.append(line)
    return new_lines

new_cells = []
for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        src_text = "".join(cell['source'])
        
        # Apply simulator comments to the simulator cell
        if "class Robot_c" in src_text or "class Obstacle_c" in src_text:
            cell['source'] = inject_comments(cell['source'], SIMULATOR_COMMENTS)
            new_cells.append(create_md_cell("---\n## 1. Módulo del Simulador Robótico\nFísica pura: cinemática $SO(2)$, sensores IR (trigonometría `atan2`), obstáculos (coordenadas polares), paredes (interpolación LERP) y colisiones (resolución por normal)."))
            if 'diagrama_Arquitectura_Robot.png' in diagrams:
                new_cells.append(create_img_cell("Diagrama: Arquitectura Interna del Robot", diagrams['diagrama_Arquitectura_Robot.png'], 'diagrama_Arquitectura_Robot.png'))
            if 'diagrama_Flujo_Sensores_a_Motores.png' in diagrams:
                new_cells.append(create_img_cell("Diagrama: Pipeline Sensor → Decisión → Motor", diagrams['diagrama_Flujo_Sensores_a_Motores.png'], 'diagrama_Flujo_Sensores_a_Motores.png'))
        
        elif "class Controller_c" in src_text or "class Map_c" in src_text:
            cell['source'] = inject_comments(cell['source'], CONTROLLER_COMMENTS)
            new_cells.append(create_md_cell("---\n## 2. Controlador de Subsunción y Perceptrón\nEl cerebro del robot. Las capas L3→L0 forman una jerarquía estricta: **L3 (Escape)** > **L2 (Evasión Reactiva)** > **L1 (Perceptrón ML)** > **L0 (Control P a la Meta)**."))
            if 'diagrama_SPA_vs_Subfuncion.png' in diagrams:
                new_cells.append(create_img_cell("Diagrama: SPA vs Subsunción", diagrams['diagrama_SPA_vs_Subfuncion.png'], 'diagrama_SPA_vs_Subfuncion.png'))
            if 'diagrama_Arquitectura_Codigo.png' in diagrams:
                new_cells.append(create_img_cell("Diagrama: Mapeo Código ↔ Arquitectura", diagrams['diagrama_Arquitectura_Codigo.png'], 'diagrama_Arquitectura_Codigo.png'))
        
        elif "def make_scenario" in src_text:
            new_cells.append(create_md_cell("---\n## 3. Escenarios de Pruebas (E1 - E7)\n*Test Benches* para validar robustez en diferentes topologías."))
            
    new_cells.append(cell)

nb['cells'] = new_cells

with open('Entrega_Pry_Parte1_Comentado_Profundo.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print("OK: Notebook regenerado con comentarios exhaustivos.")
