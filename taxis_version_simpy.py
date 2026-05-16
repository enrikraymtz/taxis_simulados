import simpy
import random
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.animation import FuncAnimation

NUM_TAXIS_VERDES = 26
NUM_TAXIS_AMARILLOS = 12

TIEMPO_SIMULACION = 480  # minutos
HORA_INICIO = 8 * 60    # 8:00 AM
PASO_SIMULACION = 1     # minutos por frame

random.seed(10)

# FIGURA
fig, (ax, ax_grafica) = plt.subplots( 1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [2, 1]} )

ax.set_facecolor("#BFEFFF")
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)

# FONDO
def dibujar_fondo():
    # Carretera izquierda
    ax.add_patch(Rectangle((0, 28), 25, 6, color="#3A3A3A", zorder=1))

    # Carretera derecha
    ax.add_patch(Rectangle((75, 28), 25, 6, color="#3A3A3A", zorder=1))

    # Círculos redondeados
    ax.add_patch(Circle((0, 30.5), 2.5, color="#3A3A3A", zorder=1))
    ax.add_patch(Circle((100, 30.5), 2.5, color="#3A3A3A", zorder=1))

    # Carreteras verticales
    ax.add_patch(Rectangle((21, 10), 5, 40, color="#3A3A3A", zorder=1))
    ax.add_patch(Rectangle((72, 10), 5, 41, color="#3A3A3A", zorder=1))

    # Carreteras superior e inferior
    ax.add_patch(Rectangle((21, 45), 56, 6, color="#3A3A3A", zorder=1))
    ax.add_patch(Rectangle((21, 10), 56, 6, color="#3A3A3A", zorder=1))

    # Líneas amarillas
    ax.plot([0, 23], [31, 31], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([75, 100], [31, 31], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([23.5, 23.5], [13, 48], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([74.5, 74.5], [13, 48], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([24, 74.5], [48, 48], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([24, 74.5], [13, 13], color="yellow", linestyle="--", linewidth=1, zorder=2)

    # Sitio verde
    ax.add_patch(Rectangle((43, 40), 12, 15, color="green", alpha=0.9, zorder=3))
    ax.text(35, 56, "SITIO VERDE", fontweight="bold", color="green")

    # Sitio amarillo
    ax.add_patch(Rectangle((43, 5), 12, 15, color="gold", alpha=0.9, zorder=3))
    ax.text(35, 1, "SITIO AMARILLO", fontweight="bold", color="orange")

dibujar_fondo()

# RUTA PARA TAXIS OCUPADOS
ruta = [ (0, 31), (24, 31), (24, 48), (75, 48), (75, 31), (100, 31), (75, 31), (75, 13), (24, 13), (24, 31), (0, 31) ]

def posicion_en_ruta(progreso):
    distancias = []

    for i in range(len(ruta) - 1):
        x1, y1 = ruta[i]
        x2, y2 = ruta[i + 1]
        distancia = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        distancias.append(distancia)

    total = sum(distancias)
    progreso = progreso % total

    acumulado = 0

    for i, distancia in enumerate(distancias):
        if acumulado + distancia >= progreso:
            x1, y1 = ruta[i]
            x2, y2 = ruta[i + 1]

            proporcion = (progreso - acumulado) / distancia

            x = x1 + (x2 - x1) * proporcion
            y = y1 + (y2 - y1) * proporcion

            return x, y

        acumulado += distancia

    return ruta[0]

# CREAR TAXIS
taxis = []

def crear_taxis(color, cantidad):
    for i in range(cantidad):
        if color == "verde":
            sitio_x = 44 + (i % 5) * 2.2
            sitio_y = 42 + (i // 5) * 2.1
        else:
            sitio_x = 44 + (i % 5) * 2.2
            sitio_y = 7 + (i // 5) * 2.1

        taxis.append({
            "id": f"{color}_{i + 1}",
            "numero": i + 1,
            "color": color,
            "estado": "disponible",
            "sitio_x": sitio_x,
            "sitio_y": sitio_y,
            "velocidad": random.uniform(1.5, 3.5),
            "offset": random.uniform(0, 200)
        })

crear_taxis("verde", NUM_TAXIS_VERDES)
crear_taxis("amarillo", NUM_TAXIS_AMARILLOS)

# SIMULACIÓN CON SIMPY
env = simpy.Environment()

def proceso_taxi(env, taxi):
    while True:
        # Taxi disponible esperando cliente
        taxi["estado"] = "disponible"

        tiempo_espera_cliente = random.randint(5, 35)
        yield env.timeout(tiempo_espera_cliente)

        # Taxi ocupado
        taxi["estado"] = "ocupado"

        print(
            f"[{formato_hora(env.now)}] Taxi {taxi['color'].upper()} "
            f"{taxi['numero']} ocupado"
        )

        tiempo_viaje = random.randint(10, 55)
        yield env.timeout(tiempo_viaje)

        # Taxi liberado
        taxi["estado"] = "disponible"

        print(
            f"[{formato_hora(env.now)}] Taxi {taxi['color'].upper()} "
            f"{taxi['numero']} liberado"
        )

for taxi in taxis:
    env.process(proceso_taxi(env, taxi))

# ELEMENTOS VISUALES DEL MAPA
puntos_verdes_disponibles, = ax.plot( [], [], linestyle="None", marker="s", color="green", markeredgecolor="white", markersize=7, zorder=5, label="Verde disponible" )

puntos_verdes_ocupados, = ax.plot( [], [], linestyle="None", marker="o", color="limegreen", markersize=6, zorder=5, label="Verde ocupado" )

puntos_amarillos_disponibles, = ax.plot( [], [], linestyle="None", marker="s", color="gold", markeredgecolor="black", markersize=7, zorder=5, label="Amarillo disponible" )

puntos_amarillos_ocupados, = ax.plot( [], [], linestyle="None", marker="o", color="orange", markeredgecolor="black", markersize=6, zorder=5, label="Amarillo ocupado" )

ax.legend(loc="upper right")

# GRÁFICA DE BARRAS
categorias = [ "Verdes\ndisponibles", "Verdes\nocupados", "Amarillos\ndisponibles", "Amarillos\nocupados"]

valores_iniciales = [ NUM_TAXIS_VERDES, 0, NUM_TAXIS_AMARILLOS, 0 ]

colores_barras = [ "green", "limegreen", "gold", "orange" ]

barras = ax_grafica.bar( categorias, valores_iniciales, color=colores_barras )

ax_grafica.set_ylim(0, max(NUM_TAXIS_VERDES, NUM_TAXIS_AMARILLOS) + 5)
ax_grafica.set_ylabel("Cantidad de taxis")
ax_grafica.set_title("Estado actual de taxis")
ax_grafica.grid(axis="y", alpha=0.3)

textos_barras = []

for barra in barras:
    texto = ax_grafica.text( barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.5, str(int(barra.get_height())), ha="center", fontweight="bold" )
    textos_barras.append(texto)

# FUNCIONES AUXILIARES
def formato_hora(minutos_simulados):
    minutos_totales = HORA_INICIO + int(minutos_simulados)

    hora = (minutos_totales // 60) % 24
    minuto = minutos_totales % 60

    return f"{hora:02d}:{minuto:02d}"

def contar_taxis():
    verdes_disp = 0
    verdes_ocu = 0
    amarillos_disp = 0
    amarillos_ocu = 0

    for taxi in taxis:
        if taxi["color"] == "verde" and taxi["estado"] == "disponible":
            verdes_disp += 1

        elif taxi["color"] == "verde" and taxi["estado"] == "ocupado":
            verdes_ocu += 1

        elif taxi["color"] == "amarillo" and taxi["estado"] == "disponible":
            amarillos_disp += 1

        elif taxi["color"] == "amarillo" and taxi["estado"] == "ocupado":
            amarillos_ocu += 1

    return verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu

# UPDATE DE ANIMACIÓN
def update(frame):
    if env.now < TIEMPO_SIMULACION:
        env.run(until=min(env.now + PASO_SIMULACION, TIEMPO_SIMULACION))

    vx_disp, vy_disp = [], []
    vx_ocu, vy_ocu = [], []

    ax_disp, ay_disp = [], []
    ax_ocu, ay_ocu = [], []

    for taxi in taxis:
        if taxi["estado"] == "disponible":
            x = taxi["sitio_x"]
            y = taxi["sitio_y"]
        else:
            progreso = env.now * taxi["velocidad"] + taxi["offset"]
            x, y = posicion_en_ruta(progreso)

        if taxi["color"] == "verde":
            if taxi["estado"] == "disponible":
                vx_disp.append(x)
                vy_disp.append(y)
            else:
                vx_ocu.append(x)
                vy_ocu.append(y)
        else:
            if taxi["estado"] == "disponible":
                ax_disp.append(x)
                ay_disp.append(y)
            else:
                ax_ocu.append(x)
                ay_ocu.append(y)

    puntos_verdes_disponibles.set_data(vx_disp, vy_disp)
    puntos_verdes_ocupados.set_data(vx_ocu, vy_ocu)

    puntos_amarillos_disponibles.set_data(ax_disp, ay_disp)
    puntos_amarillos_ocupados.set_data(ax_ocu, ay_ocu)

    verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu = contar_taxis()

    valores_barras = [ verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu ]

    for barra, valor, texto in zip(barras, valores_barras, textos_barras):
        barra.set_height(valor)

        texto.set_y(valor + 0.5)
        texto.set_text(str(valor))

    ax.set_title(
        f"SITIOS DE TAXIS TEPOSCOLULA | Hora: {formato_hora(env.now)}",
        fontweight="bold"
    )

    return ( puntos_verdes_disponibles, puntos_verdes_ocupados, puntos_amarillos_disponibles, puntos_amarillos_ocupados, *barras, *textos_barras )

# ANIMACIÓN
ani = FuncAnimation(fig,update,frames=TIEMPO_SIMULACION,interval=80,blit=False)

plt.tight_layout()
plt.show()