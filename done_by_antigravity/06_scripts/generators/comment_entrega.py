import json
import re

with open('Entrega_Pry_Parte1.ipynb', 'r') as f:
    nb = json.load(f)

# Funciones auxiliares para reemplazar de forma segura
def add_comments_to_cell(cell_source):
    if not isinstance(cell_source, list):
        return cell_source
    
    text = "".join(cell_source)
    
    # Comentarios para Robot_c
    text = text.replace("def updatePosition(self, vl, vr):", 
                        "def updatePosition(self, vl, vr):\n        # --- CINEMÁTICA DIRECTA ---\n        # vl, vr: Velocidades de las ruedas izquierda y derecha (-1.0 a 1.0)")
    text = text.replace("r_matrix = [(vl/2)+(vr/2), 0, (vr-vl)/self.wheel_sep]", 
                        "# Vector cinemático local: [Avance_X, Deriva_Y (cero), Rotacion_Theta]\n        r_matrix = [(vl/2)+(vr/2), 0, (vr-vl)/self.wheel_sep]")
    text = text.replace("k_matrix = [", 
                        "# Matriz de rotación SO(2) para proyectar el movimiento local en el plano global X,Y\n        k_matrix = [")
    text = text.replace("result_matrix = np.matmul(k_matrix, r_matrix)", 
                        "# Producto punto para transformar el vector de movimiento\n        result_matrix = np.matmul(k_matrix, r_matrix)")

    # Comentarios para ProxSensor_c
    text = text.replace("def scanFor(self, obstruction):", 
                        "def scanFor(self, obstruction):\n        # --- RAYCASTING TRIGONOMÉTRICO ---")
    text = text.replace("distance = np.sqrt( ((obstruction.x - self.x)**2) + ((obstruction.y - self.y)**2) )", 
                        "# Distancia Euclidiana (Teorema de Pitágoras) entre sensor y obstáculo\n        distance = np.sqrt( ((obstruction.x - self.x)**2) + ((obstruction.y - self.y)**2) )")
    text = text.replace("a2o = atan2( (obstruction.y - self.y), (obstruction.x - self.x) )", 
                        "# atan2 halla el ángulo absoluto en el rango [-pi, pi] usando los signos correctos de X e Y\n        a2o = atan2( (obstruction.y - self.y), (obstruction.x - self.x) )")
    text = text.replace("angle_between = atan2( sin(self.theta - a2o), cos(self.theta - a2o) )", 
                        "# Diferencia angular relativa entre hacia dónde mira el robot y dónde está el obstáculo\n        angle_between = atan2( sin(self.theta - a2o), cos(self.theta - a2o) )")

    # Comentarios para Controller_c
    text = text.replace("def _angle_to_goal(self, robot, objetivo):", 
                        "def _angle_to_goal(self, robot, objetivo):\n        # --- CÁLCULO DE ERROR ANGULAR ---")
    text = text.replace("return (err + np.pi) % (2 * np.pi) - np.pi", 
                        "# Normalización mágica al dominio [-pi, pi] para evitar giros superiores a 180 grados\n        return (err + np.pi) % (2 * np.pi) - np.pi")
    
    text = text.replace("def _layer_L0_goal(self, robot, objetivo):", 
                        "def _layer_L0_goal(self, robot, objetivo):\n        # --- CAPA L0: CONTROL PROPORCIONAL P ---\n        # Calcula el error y genera un giro proporcional (K * error) para ir hacia la meta")
    text = text.replace("turn = self.K_TURN_GOAL * np.clip(err, -np.pi/2, np.pi/2)", 
                        "# Control P estricto: Multiplica el error angular por la Ganancia Proporcional (Kp)\n        turn = self.K_TURN_GOAL * np.clip(err, -np.pi/2, np.pi/2)")
    
    text = text.replace("def _wall_left(self, robot):", 
                        "def _wall_left(self, robot):\n        # --- CAPA L1: PERCEPTIÓN (MACHINE LEARNING) ---")
    text = text.replace("pred = _MODEL.predict_proba(_SCALER.transform(lecturas))", 
                        "# 1. Estandarización (Z-Score) vía _SCALER para evitar Domain Shift.\n        # 2. Inferencia (Forward Pass) vía _MODEL para predecir la probabilidad de pared.\n        pred = _MODEL.predict_proba(_SCALER.transform(lecturas))")
    
    text = text.replace("def _layer_L3_escape(self, robot, objetivo):", 
                        "def _layer_L3_escape(self, robot, objetivo):\n        # --- CAPA L3: SUPERVIVENCIA (ESCAPE HEURÍSTICO) ---")
    text = text.replace("self._last_decision = 'L3_escape'", 
                        "self._last_decision = 'L3_escape' # Silencia todas las capas inferiores de la arquitectura")
                        
    text = text.replace("def update(self, robot, objetivo):", 
                        "def update(self, robot, objetivo):\n        # --- ÁRBITRO DE SUBSUNCIÓN (PRIORIDAD ESTRICTA TOP-DOWN) ---")
    text = text.replace("if self.map_visits.map[x_grid, y_grid] > self.LOOP_TH:", 
                        "# CAPA L3: Si la densidad de visitas supera el umbral, estamos atrapados en un laberinto en U\n        if self.map_visits.map[x_grid, y_grid] > self.LOOP_TH:")
    text = text.replace("if front < self.SAFE_FRONT:", 
                        "# CAPA L2: Evitación reactiva de colisiones frontales inminentes\n        if front < self.SAFE_FRONT:")
    text = text.replace("if self._wall_left(robot):", 
                        "# CAPA L1: Seguimiento de pared dictaminado por la Inteligencia Artificial\n        if self._wall_left(robot):")
    text = text.replace("return self._layer_L0_goal(robot, objetivo)", 
                        "# CAPA L0: Si ninguna capa de supervivencia se activa, dirígete a la meta\n        return self._layer_L0_goal(robot, objetivo)")

    # Volver a formato de lista de lineas conservando los \n
    lines = text.split('\n')
    new_source = [line + '\n' for line in lines[:-1]]
    if lines:
        new_source.append(lines[-1])
        
    return new_source

for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        cell['source'] = add_comments_to_cell(cell['source'])

with open('Entrega_Pry_Parte1_Comentado.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print("Entrega_Pry_Parte1_Comentado.ipynb creado con éxito.")
