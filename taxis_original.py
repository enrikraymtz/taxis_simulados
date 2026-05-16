import simpy
import random
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.animation import FuncAnimation

NUM_TAXIS_VERDES = 26
NUM_TAXIS_NARANJAS = 12 
TIEMPO_SIMULACION = 480 
HORA_INICIO = ()
SEPARACION = 12 

fig, ax = plt.subplots(figsize=(12, 6))
ax.set_facecolor('#BFEFFF')
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)

def dibujar_fondo():

    # CARRETERA IZQUIERDA
    ax.add_patch(Rectangle((0, 28), 25, 6, color='#3A3A3A', zorder=1))
    # CARRETERA DERECHA
    ax.add_patch(Rectangle((75, 28),25, 6, color='#3A3A3A', zorder=1))
    # CÍRCULOS REDONDEADOS
    ax.add_patch(Circle((0, 30.5), 2.5, color='#3A3A3A', zorder=1))
    ax.add_patch(Circle((100, 30.5), 2.5, color='#3A3A3A', zorder=1))

    # CARRETERAS VERTICALES
    ax.add_patch(Rectangle((21, 10), 5, 40, color='#3A3A3A', zorder=1))
    ax.add_patch(Rectangle((72, 10), 5, 41, color='#3A3A3A', zorder=1))

    # CARRETERAS SUPERIOR E INFERIOR
    ax.add_patch(Rectangle((21, 45), 56, 6, color='#3A3A3A', zorder=1))
    ax.add_patch(Rectangle((21, 10), 56, 6, color='#3A3A3A', zorder=1))

    ax.plot([0, 23], [31, 31], color='yellow', linestyle='--', linewidth=1, zorder=2)
    
    # Franja en carretera derecha 
    ax.plot([75, 100], [31, 31], color='yellow', linestyle='--', linewidth=1, zorder=2)
    
    # Franja en carretera vertical izquierda
    ax.plot([23.5, 23.5], [13, 48], color='yellow', linestyle='--', linewidth=1, zorder=2)
    
    # Franja vertical derecha 
    ax.plot([74.5, 74.5], [13, 48], color='yellow', linestyle='--', linewidth=1, zorder=2)
    
    # Franja en carretera superior 
    ax.plot([24, 74.5], [48, 48], color='yellow', linestyle='--', linewidth=1, zorder=2)
    
    # Franja inferior 
    ax.plot([24, 74.5], [13, 13], color='yellow', linestyle='--', linewidth=1, zorder=2)

    # SITIO VERDE
    ax.add_patch(Rectangle((43, 40), 12, 15,
                           color='green', alpha=0.9))

    # SITIO NARANJA
    ax.add_patch(Rectangle((43, 5), 12, 15,
                           color='orange', alpha=0.9))

    # TEXTOS
    ax.text(35, 56, "SITIO VERDE",
            fontweight='bold', color='black')

    ax.text(35, 1, "SITIO NARANJA",
            fontweight='bold', color='black')

    # Sitios
    ax.add_patch(Rectangle((43, 40), 12, 15, color='green', alpha=0.9))
    ax.add_patch(Rectangle((43, 5), 12, 15, color='orange', alpha=0.9))
    ax.text(35, 56, "SITIO VERDE", fontweight='bold', color='green')
    ax.text(35, 1, "SITIO NARANJA", fontweight='bold', color='orange')

dibujar_fondo()

taxis_visuales = []

# Crear lista de colores
colores = (['green'] * NUM_TAXIS_VERDES) + \
          (['orange'] * NUM_TAXIS_NARANJAS)

# Mezclar aleatoriamente
random.shuffle(colores)

# Crear taxis
for i, color in enumerate(colores):

    taxis_visuales.append({
        'x': i * -SEPARACION,
        'y': 30,
        'color': color,
        'estado': 'camino',
        'vel': random.uniform(0.5, 0.9),

        'y_destino': 48 if color == 'green' else 13
    })
puntos_v, = ax.plot([], [], 'gs', markersize=7, zorder=5)
puntos_n, = ax.plot([], [], 's', color='orange', markersize=7, zorder=5)

def update(frame):
    vx, vy = [], []
    nx, ny = [], []

    for t in taxis_visuales:
        # Camino recto inicial
        if t['estado'] == 'camino':
            t['x'] += t['vel']
            if t['x'] >= 24: t['estado'] = 'entrando'
        
        #Subiendo o bajando al sitio
        elif t['estado'] == 'entrando':
            if t['color'] == 'green' and t['y'] < t['y_destino']: 
                t['y'] += t['vel']
            elif t['color'] == 'orange' and t['y'] > t['y_destino']: 
                t['y'] -= t['vel']
            else: 
                t['estado'] = 'en_sitio'
        
        elif t['estado'] == 'en_sitio':
            t['x'] += t['vel']
            if t['x'] >= 76: t['estado'] = 'saliendo'
            
        #Regresando al carril central y saliendo
        elif t['estado'] == 'saliendo':
            if t['y'] > 30.1: t['y'] -= t['vel']
            elif t['y'] < 29.9: t['y'] += t['vel']
            else:
                t['x'] += t['vel']
                if t['x'] > 105: 
                    t['x'] = -((NUM_TAXIS_VERDES + NUM_TAXIS_NARANJAS - 1) * SEPARACION)
                    t['estado'] = 'camino'
                    t['y'] = 30

        # Separar colores para la gráfica
        if t['color'] == 'green':
            vx.append(t['x']); vy.append(t['y'])
        else:
            nx.append(t['x']); ny.append(t['y'])

    puntos_v.set_data(vx, vy)
    puntos_n.set_data(nx, ny)
    return puntos_v, puntos_n

ani = FuncAnimation(fig, update, frames=100, interval=60, blit=True)
plt.title("SITIOS DE TAXIS TEPOSCOLULA")
plt.show()