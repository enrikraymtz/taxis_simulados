import simpy
import random
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.animation import FuncAnimation

NUM_TAXIS_VERDES = 26
NUM_TAXIS_AMARILLOS = 12

TIEMPO_SIMULACION = 480
HORA_INICIO = 8 * 60
PASO_SIMULACION = 1

random.seed(10)

fig, (ax, ax_grafica) = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [2, 1]})

ax.set_facecolor("#BFEFFF")
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)

COLORES = {
    "verde": {"libre": "green", "ocupado": "limegreen", "cabina_libre": "#2ecc71", "cabina_ocupado": "#98fb98"},
    "amarillo": {"libre": "gold", "ocupado": "orange", "cabina_libre": "#ffe066", "cabina_ocupado": "#ffb347"}
}

def dibujar_fondo():
    ax.add_patch(Rectangle((0, 28), 25, 6, color="#3A3A3A", zorder=1))
    ax.add_patch(Rectangle((75, 28), 25, 6, color="#3A3A3A", zorder=1))

    ax.add_patch(Circle((0, 30.5), 2.5, color="#3A3A3A", zorder=1))
    ax.add_patch(Circle((100, 30.5), 2.5, color="#3A3A3A", zorder=1))

    ax.add_patch(Rectangle((21, 10), 5, 40, color="#3A3A3A", zorder=1))
    ax.add_patch(Rectangle((72, 10), 5, 41, color="#3A3A3A", zorder=1))

    ax.add_patch(Rectangle((21, 45), 56, 6, color="#3A3A3A", zorder=1))
    ax.add_patch(Rectangle((21, 10), 56, 6, color="#3A3A3A", zorder=1))

    ax.plot([0, 23], [31, 31], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([75, 100], [31, 31], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([23.5, 23.5], [13, 48], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([74.5, 74.5], [13, 48], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([24, 74.5], [48, 48], color="yellow", linestyle="--", linewidth=1, zorder=2)
    ax.plot([24, 74.5], [13, 13], color="yellow", linestyle="--", linewidth=1, zorder=2)

    ax.add_patch(Rectangle((43, 40), 12, 15, color="green", alpha=0.9, zorder=3))
    ax.text(35, 56, "SITIO VERDE", fontweight="bold", color="green")

    ax.add_patch(Rectangle((43, 5), 12, 15, color="gold", alpha=0.9, zorder=3))
    ax.text(35, 1, "SITIO AMARILLO", fontweight="bold", color="orange")

dibujar_fondo()

ruta = [(0, 31), (24, 31), (24, 48), (75, 48), (75, 31), (100, 31), (75, 31), (75, 13), (24, 13), (24, 31), (0, 31)]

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
            "id": f"{color}_{i + 1}", "numero": i + 1, "color": color, "estado": "disponible",
            "sitio_x": sitio_x, "sitio_y": sitio_y, "velocidad": random.uniform(1.5, 3.5),
            "offset": random.uniform(0, 200), "body": None, "cabin": None, "rueda_iz": None, "rueda_de": None
        })

crear_taxis("verde", NUM_TAXIS_VERDES)
crear_taxis("amarillo", NUM_TAXIS_AMARILLOS)

env = simpy.Environment()

def formato_hora(minutos_simulados):
    minutos_totales = HORA_INICIO + int(minutos_simulados)
    hora = (minutos_totales // 60) % 24
    minuto = minutos_totales % 60
    return f"{hora:02d}:{minuto:02d}"

def proceso_taxi(env, taxi):
    while True:
        taxi["estado"] = "disponible"

        tiempo_espera_cliente = random.randint(5, 35)
        yield env.timeout(tiempo_espera_cliente)

        taxi["estado"] = "ocupado"
        print(f"[{formato_hora(env.now)}] Taxi {taxi['color'].upper()} {taxi['numero']} ocupado")

        tiempo_viaje = random.randint(10, 55)
        yield env.timeout(tiempo_viaje)

        taxi["estado"] = "disponible"
        print(f"[{formato_hora(env.now)}] Taxi {taxi['color'].upper()} {taxi['numero']} liberado")

for taxi in taxis:
    env.process(proceso_taxi(env, taxi))

def crear_taxi_visual(taxi):
    x0 = taxi["sitio_x"]
    y0 = taxi["sitio_y"]
    c = COLORES[taxi["color"]]

    body = Rectangle((x0 - 1.0, y0 - 0.4), 2.0, 0.8, facecolor=c["libre"], edgecolor="white", linewidth=0.6, zorder=5)
    cabin = Rectangle((x0 - 0.5, y0 + 0.25), 1.0, 0.5, facecolor=c["cabina_libre"], edgecolor="white", linewidth=0.4, zorder=6)
    rueda_iz = Circle((x0 - 0.65, y0 - 0.45), 0.22, facecolor="#222222", edgecolor="#888888", linewidth=0.5, zorder=7)
    rueda_de = Circle((x0 + 0.65, y0 - 0.45), 0.22, facecolor="#222222", edgecolor="#888888", linewidth=0.5, zorder=7)

    ax.add_patch(body)
    ax.add_patch(cabin)
    ax.add_patch(rueda_iz)
    ax.add_patch(rueda_de)

    taxi["body"] = body
    taxi["cabin"] = cabin
    taxi["rueda_iz"] = rueda_iz
    taxi["rueda_de"] = rueda_de

for taxi in taxis:
    crear_taxi_visual(taxi)

def mover_taxi_visual(taxi, x, y):
    c = COLORES[taxi["color"]]

    if taxi["estado"] == "disponible":
        taxi["body"].set_facecolor(c["libre"])
        taxi["cabin"].set_facecolor(c["cabina_libre"])
    else:
        taxi["body"].set_facecolor(c["ocupado"])
        taxi["cabin"].set_facecolor(c["cabina_ocupado"])

    taxi["body"].set_xy((x - 1.0, y - 0.4))
    taxi["cabin"].set_xy((x - 0.5, y + 0.25))
    taxi["rueda_iz"].center = (x - 0.65, y - 0.45)
    taxi["rueda_de"].center = (x + 0.65, y - 0.45)

leyenda_verde = Rectangle((0, 0), 1, 1, facecolor="green", edgecolor="white")
leyenda_amarillo = Rectangle((0, 0), 1, 1, facecolor="gold", edgecolor="black")
leyenda_ocupado = Rectangle((0, 0), 1, 1, facecolor="orange", edgecolor="black")

ax.legend([leyenda_verde, leyenda_amarillo, leyenda_ocupado], ["Taxi verde", "Taxi amarillo", "Taxi ocupado"], loc="upper right")

categorias = ["Verdes\ndisponibles", "Verdes\nocupados", "Amarillos\ndisponibles", "Amarillos\nocupados"]
valores_iniciales = [NUM_TAXIS_VERDES, 0, NUM_TAXIS_AMARILLOS, 0]
colores_barras = ["green", "limegreen", "gold", "orange"]

barras = ax_grafica.bar(categorias, valores_iniciales, color=colores_barras)

ax_grafica.set_ylim(0, max(NUM_TAXIS_VERDES, NUM_TAXIS_AMARILLOS) + 5)
ax_grafica.set_ylabel("Cantidad de taxis")
ax_grafica.set_title("Estado actual de taxis")
ax_grafica.grid(axis="y", alpha=0.3)

textos_barras = []

for barra in barras:
    texto = ax_grafica.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.5, str(int(barra.get_height())), ha="center", fontweight="bold")
    textos_barras.append(texto)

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

def update(frame):
    if env.now < TIEMPO_SIMULACION:
        env.run(until=min(env.now + PASO_SIMULACION, TIEMPO_SIMULACION))

    for taxi in taxis:
        if taxi["estado"] == "disponible":
            x = taxi["sitio_x"]
            y = taxi["sitio_y"]
        else:
            progreso = env.now * taxi["velocidad"] + taxi["offset"]
            x, y = posicion_en_ruta(progreso)

        mover_taxi_visual(taxi, x, y)

    verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu = contar_taxis()
    valores_barras = [verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu]

    for barra, valor, texto in zip(barras, valores_barras, textos_barras):
        barra.set_height(valor)
        texto.set_y(valor + 0.5)
        texto.set_text(str(valor))

    ax.set_title(f"SITIOS DE TAXIS TEPOSCOLULA | Hora: {formato_hora(env.now)}", fontweight="bold")

    elementos_taxis = []

    for taxi in taxis:
        elementos_taxis.extend([taxi["body"], taxi["cabin"], taxi["rueda_iz"], taxi["rueda_de"]])

    return (*elementos_taxis, *barras, *textos_barras)

ani = FuncAnimation(fig, update, frames=TIEMPO_SIMULACION, interval=80, blit=False)

plt.tight_layout()
plt.show()