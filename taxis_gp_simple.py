import simpy
import random
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.animation import FuncAnimation

NUM_TAXIS_VERDES = 26
NUM_TAXIS_NARANJAS = 12
TIEMPO_SIMULACION = 480
HORA_INICIO = 8 * 60
SEPARACION = 12

env = simpy.Environment()

fig, (ax, ax_barras) = plt.subplots(1, 2, figsize=(15, 6))

ax.set_facecolor('#BFEFFF')
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)

def dibujar_fondo():

    # CARRETERA IZQUIERDA
    ax.add_patch(Rectangle((0, 28), 25, 6, color='#3A3A3A', zorder=1))

    # CARRETERA DERECHA
    ax.add_patch(Rectangle((75, 28), 25, 6, color='#3A3A3A', zorder=1))

    # CÍRCULOS REDONDEADOS
    ax.add_patch(Circle((0, 30.5), 2.5, color='#3A3A3A', zorder=1))
    ax.add_patch(Circle((100, 30.5), 2.5, color='#3A3A3A', zorder=1))

    # CARRETERAS VERTICALES
    ax.add_patch(Rectangle((21, 10), 5, 40, color='#3A3A3A', zorder=1))
    ax.add_patch(Rectangle((72, 10), 5, 41, color='#3A3A3A', zorder=1))

    # CARRETERAS SUPERIOR E INFERIOR
    ax.add_patch(Rectangle((21, 45), 56, 6, color='#3A3A3A', zorder=1))
    ax.add_patch(Rectangle((21, 10), 56, 6, color='#3A3A3A', zorder=1))

    # LÍNEAS AMARILLAS
    ax.plot([0, 23], [31, 31], color='yellow', linestyle='--', linewidth=1, zorder=2)
    ax.plot([75, 100], [31, 31], color='yellow', linestyle='--', linewidth=1, zorder=2)
    ax.plot([23.5, 23.5], [13, 48], color='yellow', linestyle='--', linewidth=1, zorder=2)
    ax.plot([74.5, 74.5], [13, 48], color='yellow', linestyle='--', linewidth=1, zorder=2)
    ax.plot([24, 74.5], [48, 48], color='yellow', linestyle='--', linewidth=1, zorder=2)
    ax.plot([24, 74.5], [13, 13], color='yellow', linestyle='--', linewidth=1, zorder=2)

    # SITIO VERDE
    ax.add_patch(Rectangle((43, 40), 12, 15, color='green', alpha=0.9))

    # SITIO NARANJA
    ax.add_patch(Rectangle((43, 5), 12, 15, color='orange', alpha=0.9))

    # TEXTOS
    ax.text(35, 56, "SITIO VERDE", fontweight='bold', color='green')
    ax.text(35, 1, "SITIO NARANJA", fontweight='bold', color='orange')


dibujar_fondo()

# --------------------------------------------------
# FUNCIÓN PARA MOSTRAR LA HORA
# --------------------------------------------------
def obtener_hora(minutos):
    total = HORA_INICIO + int(minutos)
    hora = total // 60
    minuto = total % 60
    return f"{hora:02d}:{minuto:02d}"

# --------------------------------------------------
# CREAR TAXIS
# --------------------------------------------------
taxis_visuales = []

colores = (['green'] * NUM_TAXIS_VERDES) + (['orange'] * NUM_TAXIS_NARANJAS)
random.shuffle(colores)

contador_verdes = 0
contador_naranjas = 0

for i, color in enumerate(colores):

    if color == 'green':
        contador_verdes += 1
        numero = contador_verdes
    else:
        contador_naranjas += 1
        numero = contador_naranjas

    taxis_visuales.append({
        'numero': numero,
        'x': i * -SEPARACION,
        'y': 30,
        'color': color,
        'estado': 'camino',
        'servicio': 'disponible',
        'vel': random.uniform(0.5, 0.9),
        'y_destino': 48 if color == 'green' else 13
    })

# --------------------------------------------------
# SIMULACIÓN CON SIMPY
# --------------------------------------------------
def proceso_taxi(env, taxi):

    while True:
        # El taxi está disponible esperando cliente
        taxi['servicio'] = 'disponible'

        tiempo_espera = random.randint(5, 30)
        yield env.timeout(tiempo_espera)

        # El taxi se ocupa
        taxi['servicio'] = 'ocupado'

        print(
            f"[{obtener_hora(env.now)}] "
            f"Taxi {taxi['color']} #{taxi['numero']} ocupado"
        )

        tiempo_viaje = random.randint(10, 45)
        yield env.timeout(tiempo_viaje)

        # El taxi se libera
        taxi['servicio'] = 'disponible'

        print(
            f"[{obtener_hora(env.now)}] "
            f"Taxi {taxi['color']} #{taxi['numero']} liberado"
        )

# Iniciar un proceso por cada taxi
for taxi in taxis_visuales:
    env.process(proceso_taxi(env, taxi))

# --------------------------------------------------
# PUNTOS DE LOS TAXIS
# --------------------------------------------------
puntos_v, = ax.plot([], [], 'gs', markersize=7, zorder=5)
puntos_n, = ax.plot([], [], 's', color='orange', markersize=7, zorder=5)

# --------------------------------------------------
# GRÁFICA DE BARRAS
# --------------------------------------------------
categorias = [
    'Verdes\nDisponibles',
    'Verdes\nOcupados',
    'Naranjas\nDisponibles',
    'Naranjas\nOcupados'
]

valores = [
    NUM_TAXIS_VERDES,
    0,
    NUM_TAXIS_NARANJAS,
    0
]

barras = ax_barras.bar(
    categorias,
    valores,
    color=['green', 'limegreen', 'orange', 'darkorange']
)

ax_barras.set_ylim(0, NUM_TAXIS_VERDES + 5)
ax_barras.set_title("Estado de taxis")
ax_barras.set_ylabel("Cantidad")

textos_barras = []

for barra in barras:
    texto = ax_barras.text(
        barra.get_x() + barra.get_width() / 2,
        barra.get_height() + 0.5,
        str(int(barra.get_height())),
        ha='center',
        fontweight='bold'
    )
    textos_barras.append(texto)

# --------------------------------------------------
# CONTAR TAXIS
# --------------------------------------------------
def contar_taxis():

    verdes_disponibles = 0
    verdes_ocupados = 0
    naranjas_disponibles = 0
    naranjas_ocupados = 0

    for taxi in taxis_visuales:

        if taxi['color'] == 'green':

            if taxi['servicio'] == 'disponible':
                verdes_disponibles += 1
            else:
                verdes_ocupados += 1

        else:

            if taxi['servicio'] == 'disponible':
                naranjas_disponibles += 1
            else:
                naranjas_ocupados += 1

    return verdes_disponibles, verdes_ocupados, naranjas_disponibles, naranjas_ocupados

# --------------------------------------------------
# ACTUALIZAR ANIMACIÓN
# --------------------------------------------------
def update(frame):

    # Avanzar la simulación de SimPy
    if env.now < TIEMPO_SIMULACION:
        env.run(until=env.now + 1)

    vx, vy = [], []
    nx, ny = [], []

    for t in taxis_visuales:

        # Camino recto inicial
        if t['estado'] == 'camino':
            t['x'] += t['vel']

            if t['x'] >= 24:
                t['estado'] = 'entrando'

        # Subiendo o bajando al sitio
        elif t['estado'] == 'entrando':

            if t['color'] == 'green' and t['y'] < t['y_destino']:
                t['y'] += t['vel']

            elif t['color'] == 'orange' and t['y'] > t['y_destino']:
                t['y'] -= t['vel']

            else:
                t['estado'] = 'en_sitio'

        # Avanza dentro del sitio
        elif t['estado'] == 'en_sitio':
            t['x'] += t['vel']

            if t['x'] >= 76:
                t['estado'] = 'saliendo'

        # Regresando al carril central y saliendo
        elif t['estado'] == 'saliendo':

            if t['y'] > 30.1:
                t['y'] -= t['vel']

            elif t['y'] < 29.9:
                t['y'] += t['vel']

            else:
                t['x'] += t['vel']

                if t['x'] > 105:
                    t['x'] = -((NUM_TAXIS_VERDES + NUM_TAXIS_NARANJAS - 1) * SEPARACION)
                    t['estado'] = 'camino'
                    t['y'] = 30

        # Separar colores para dibujar
        if t['color'] == 'green':
            vx.append(t['x'])
            vy.append(t['y'])
        else:
            nx.append(t['x'])
            ny.append(t['y'])

    puntos_v.set_data(vx, vy)
    puntos_n.set_data(nx, ny)

    # Actualizar barras
    vd, vo, nd, no = contar_taxis()

    nuevos_valores = [vd, vo, nd, no]

    for barra, valor, texto in zip(barras, nuevos_valores, textos_barras):
        barra.set_height(valor)
        texto.set_text(str(valor))
        texto.set_y(valor + 0.5)

    ax.set_title(
        f"SITIOS DE TAXIS TEPOSCOLULA | Hora: {obtener_hora(env.now)}"
    )

    return puntos_v, puntos_n

# --------------------------------------------------
# EJECUTAR ANIMACIÓN
# --------------------------------------------------
ani = FuncAnimation(
    fig,
    update,
    frames=TIEMPO_SIMULACION,
    interval=60,
    blit=False
)

plt.tight_layout()
plt.show()