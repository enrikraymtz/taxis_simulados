# Simulación de sitios de taxis con SimPy y Matplotlib

Este proyecto crea una simulación animada de taxis usando **SimPy** para controlar la lógica de eventos y **Matplotlib** para dibujar el mapa, los taxis y una gráfica de barras en tiempo real.

La simulación representa dos sitios de taxis:

- **Sitio verde**, ubicado en la parte superior del mapa.
- **Sitio amarillo**, ubicado en la parte inferior del mapa.

Los taxis pueden estar en dos estados principales:

- **Disponible**: el taxi permanece estacionado en su sitio.
- **Ocupado**: el taxi se mueve por una ruta dentro del mapa.

---

## 1. Librerías utilizadas

```python
import simpy
import random
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.animation import FuncAnimation
```

### ¿Para qué sirve cada librería?

| Librería | Función |
|---|---|
| `simpy` | Controla la simulación por eventos, como esperar cliente, ocupar taxi y liberar taxi. |
| `random` | Genera valores aleatorios para tiempos de espera, duración de viajes, velocidad y separación visual. |
| `matplotlib.pyplot` | Permite crear la ventana, el mapa y la gráfica. |
| `Rectangle` | Dibuja rectángulos, como carreteras, sitios, carrocerías y cabinas de taxis. |
| `Circle` | Dibuja círculos, como ruedas de taxis y bordes redondeados de la carretera. |
| `FuncAnimation` | Actualiza la animación frame por frame. |

---

## 2. Configuración inicial

```python
NUM_TAXIS_VERDES = 26
NUM_TAXIS_AMARILLOS = 12

TIEMPO_SIMULACION = 480
HORA_INICIO = 8 * 60
PASO_SIMULACION = 1
```

### Explicación

| Variable | Descripción |
|---|---|
| `NUM_TAXIS_VERDES` | Cantidad de taxis verdes en la simulación. |
| `NUM_TAXIS_AMARILLOS` | Cantidad de taxis amarillos en la simulación. |
| `TIEMPO_SIMULACION` | Duración total de la simulación en minutos. En este caso, 480 minutos equivalen a 8 horas. |
| `HORA_INICIO` | Hora inicial convertida a minutos. `8 * 60` representa las 8:00 AM. |
| `PASO_SIMULACION` | Cantidad de minutos simulados que avanza cada frame. |

La simulación inicia a las **8:00 AM** y dura **8 horas**, por lo tanto termina alrededor de las **4:00 PM**.

---

## 3. Semilla aleatoria

```python
random.seed(10)
```

Esta línea permite que los valores aleatorios se repitan cada vez que se ejecuta el programa.

Esto es útil para pruebas o exposiciones, porque la simulación se comporta igual en cada ejecución.

Si se elimina esta línea, los taxis tendrán tiempos, velocidades y movimientos diferentes cada vez que se ejecute el programa.

---

## 4. Creación de la ventana

```python
fig, (ax, ax_grafica) = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [2, 1]})
```

Esta línea crea una ventana con dos áreas:

| Elemento | Uso |
|---|---|
| `ax` | Área donde se dibuja el mapa. |
| `ax_grafica` | Área donde se dibuja la gráfica de barras. |

La opción:

```python
gridspec_kw={"width_ratios": [2, 1]}
```

indica que el mapa ocupará el doble de espacio que la gráfica.

---

## 5. Configuración del mapa

```python
ax.set_facecolor("#BFEFFF")
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)
```

### Explicación

| Línea | Función |
|---|---|
| `ax.set_facecolor("#BFEFFF")` | Coloca un color azul claro como fondo del mapa. |
| `ax.set_xlim(0, 100)` | Define el ancho del mapa desde 0 hasta 100 unidades. |
| `ax.set_ylim(0, 60)` | Define el alto del mapa desde 0 hasta 60 unidades. |

El mapa funciona como un plano de coordenadas de **100 unidades de ancho** por **60 unidades de alto**.

---

## 6. Diccionario de colores

```python
COLORES = {
    "verde": {"libre": "green", "ocupado": "limegreen", "cabina_libre": "#2ecc71", "cabina_ocupado": "#98fb98"},
    "amarillo": {"libre": "gold", "ocupado": "orange", "cabina_libre": "#ffe066", "cabina_ocupado": "#ffb347"}
}
```

Este diccionario define los colores usados por los taxis.

Cada color tiene variantes para los estados:

- Libre.
- Ocupado.

Por ejemplo, un taxi verde disponible usa `green`, mientras que un taxi verde ocupado usa `limegreen`.

También se define el color de la cabina para cada estado.

---

## 7. Función `dibujar_fondo()`

```python
def dibujar_fondo():
```

Esta función dibuja todos los elementos estáticos del mapa.

Es decir, todo lo que no cambia durante la simulación:

- Carreteras.
- Líneas amarillas.
- Sitio verde.
- Sitio amarillo.
- Textos.

### Carreteras

Las carreteras se dibujan con rectángulos:

```python
ax.add_patch(Rectangle((0, 28), 25, 6, color="#3A3A3A", zorder=1))
```

La estructura básica de `Rectangle` es:

```python
Rectangle((x, y), ancho, alto)
```

Por ejemplo:

```python
Rectangle((0, 28), 25, 6)
```

significa que el rectángulo inicia en la coordenada `(0, 28)`, tiene 25 unidades de ancho y 6 de alto.

### Bordes redondeados

```python
ax.add_patch(Circle((0, 30.5), 2.5, color="#3A3A3A", zorder=1))
```

Los círculos ayudan a que los extremos de la carretera se vean redondeados.

### Líneas amarillas

```python
ax.plot([0, 23], [31, 31], color="yellow", linestyle="--", linewidth=1, zorder=2)
```

Estas líneas representan la división de la carretera.

El argumento:

```python
linestyle="--"
```

hace que la línea sea punteada.

### Sitios de taxis

El sitio verde se dibuja así:

```python
ax.add_patch(Rectangle((43, 40), 12, 15, color="green", alpha=0.9, zorder=3))
ax.text(35, 56, "SITIO VERDE", fontweight="bold", color="green")
```

El sitio amarillo se dibuja así:

```python
ax.add_patch(Rectangle((43, 5), 12, 15, color="gold", alpha=0.9, zorder=3))
ax.text(35, 1, "SITIO AMARILLO", fontweight="bold", color="orange")
```

Después se llama a la función:

```python
dibujar_fondo()
```

Con esto se dibuja el fondo antes de iniciar la animación.

---

## 8. Ruta de taxis ocupados

```python
ruta = [(0, 31), (24, 31), (24, 48), (75, 48), (75, 31), (100, 31), (75, 31), (75, 13), (24, 13), (24, 31), (0, 31)]
```

Esta lista contiene los puntos por donde se mueven los taxis cuando están ocupados.

Cada punto representa una coordenada del mapa:

```python
(x, y)
```

Por ejemplo:

```python
(0, 31)
```

representa una posición dentro del mapa.

El taxi avanza de un punto al siguiente, formando una ruta sobre las carreteras.

---

## 9. Función `posicion_en_ruta(progreso)`

```python
def posicion_en_ruta(progreso):
```

Esta función calcula la posición exacta de un taxi ocupado dentro de la ruta.

### ¿Qué recibe?

Recibe el parámetro `progreso`, que representa cuánto ha avanzado el taxi dentro del recorrido.

### ¿Qué hace internamente?

Primero calcula la distancia entre cada par de puntos de la ruta:

```python
distancia = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
```

Esta es la fórmula de distancia entre dos puntos.

Luego suma todas las distancias:

```python
total = sum(distancias)
```

Después convierte la ruta en un circuito:

```python
progreso = progreso % total
```

Esto hace que cuando el taxi llegue al final de la ruta, vuelva a comenzar desde el inicio.

Finalmente, calcula una posición intermedia entre dos puntos:

```python
x = x1 + (x2 - x1) * proporcion
y = y1 + (y2 - y1) * proporcion
```

Gracias a esto, los taxis se mueven suavemente y no brincan de punto en punto.

---

## 10. Lista de taxis

```python
taxis = []
```

Esta lista guarda todos los taxis de la simulación.

Cada taxi se representa mediante un diccionario con sus datos:

- Identificador.
- Número.
- Color.
- Estado.
- Posición en su sitio.
- Velocidad.
- Elementos visuales.

---

## 11. Función `crear_taxis(color, cantidad)`

```python
def crear_taxis(color, cantidad):
```

Esta función crea los taxis de un color específico.

Se usa así:

```python
crear_taxis("verde", NUM_TAXIS_VERDES)
crear_taxis("amarillo", NUM_TAXIS_AMARILLOS)
```

### Posición dentro del sitio

Para taxis verdes:

```python
sitio_x = 44 + (i % 5) * 2.2
sitio_y = 42 + (i // 5) * 2.1
```

Para taxis amarillos:

```python
sitio_x = 44 + (i % 5) * 2.2
sitio_y = 7 + (i // 5) * 2.1
```

El operador:

```python
i % 5
```

sirve para distribuir los taxis en columnas.

El operador:

```python
i // 5
```

sirve para distribuir los taxis en filas.

### Datos de cada taxi

Cada taxi se guarda así:

```python
taxis.append({
    "id": f"{color}_{i + 1}", "numero": i + 1, "color": color, "estado": "disponible",
    "sitio_x": sitio_x, "sitio_y": sitio_y, "velocidad": random.uniform(1.5, 3.5),
    "offset": random.uniform(0, 200), "body": None, "cabin": None, "rueda_iz": None, "rueda_de": None
})
```

### Campos principales

| Campo | Descripción |
|---|---|
| `id` | Identificador único del taxi. |
| `numero` | Número del taxi. |
| `color` | Puede ser `verde` o `amarillo`. |
| `estado` | Puede ser `disponible` u `ocupado`. |
| `sitio_x` | Posición X cuando el taxi está en su sitio. |
| `sitio_y` | Posición Y cuando el taxi está en su sitio. |
| `velocidad` | Velocidad visual cuando el taxi está ocupado. |
| `offset` | Separación inicial para que los taxis no se muevan todos juntos. |
| `body` | Carrocería visual del taxi. |
| `cabin` | Cabina visual del taxi. |
| `rueda_iz` | Rueda izquierda. |
| `rueda_de` | Rueda derecha. |

---

## 12. Entorno de SimPy

```python
env = simpy.Environment()
```

Esta línea crea el entorno de simulación.

`env` funciona como el reloj interno del programa.

El tiempo actual de la simulación se consulta con:

```python
env.now
```

Por ejemplo, si `env.now` vale `35`, significa que han pasado 35 minutos simulados.

---

## 13. Función `formato_hora(minutos_simulados)`

```python
def formato_hora(minutos_simulados):
```

Esta función convierte los minutos simulados en una hora con formato `HH:MM`.

### Ejemplo

Si la simulación inicia a las 8:00 AM y han pasado 30 minutos:

```text
08:30
```

### Funcionamiento

```python
minutos_totales = HORA_INICIO + int(minutos_simulados)
hora = (minutos_totales // 60) % 24
minuto = minutos_totales % 60
return f"{hora:02d}:{minuto:02d}"
```

`{hora:02d}` y `{minuto:02d}` hacen que siempre se muestren dos dígitos.

Por ejemplo:

```text
08:05
```

en lugar de:

```text
8:5
```

---

## 14. Función `proceso_taxi(env, taxi)`

```python
def proceso_taxi(env, taxi):
```

Esta función define el comportamiento de cada taxi durante la simulación.

Cada taxi repite este ciclo:

1. Está disponible.
2. Espera cliente.
3. Se ocupa.
4. Realiza un viaje.
5. Se libera.
6. Vuelve a estar disponible.

### Ciclo infinito

```python
while True:
```

Permite que el taxi repita el proceso durante toda la simulación.

### Taxi disponible

```python
taxi["estado"] = "disponible"
```

El taxi comienza o vuelve a estar disponible.

### Espera de cliente

```python
tiempo_espera_cliente = random.randint(5, 35)
yield env.timeout(tiempo_espera_cliente)
```

El taxi espera entre 5 y 35 minutos simulados para conseguir cliente.

### Taxi ocupado

```python
taxi["estado"] = "ocupado"
print(f"[{formato_hora(env.now)}] Taxi {taxi['color'].upper()} {taxi['numero']} ocupado")
```

El taxi cambia a estado ocupado y se imprime un mensaje en consola.

### Duración del viaje

```python
tiempo_viaje = random.randint(10, 55)
yield env.timeout(tiempo_viaje)
```

El viaje dura entre 10 y 55 minutos simulados.

### Taxi liberado

```python
taxi["estado"] = "disponible"
print(f"[{formato_hora(env.now)}] Taxi {taxi['color'].upper()} {taxi['numero']} liberado")
```

El taxi vuelve a estar disponible y se imprime un mensaje en consola.

---

## 15. Activación de procesos

```python
for taxi in taxis:
    env.process(proceso_taxi(env, taxi))
```

Este ciclo registra cada taxi como un proceso dentro de SimPy.

Si hay 26 taxis verdes y 12 taxis amarillos, entonces se crean 38 procesos independientes.

Cada taxi tendrá su propio tiempo de espera y su propio tiempo de viaje.

---

## 16. Función `crear_taxi_visual(taxi)`

```python
def crear_taxi_visual(taxi):
```

Esta función dibuja cada taxi como un pequeño vehículo.

Cada taxi está formado por cuatro piezas:

- Carrocería.
- Cabina.
- Rueda izquierda.
- Rueda derecha.

### Carrocería

```python
body = Rectangle((x0 - 1.0, y0 - 0.4), 2.0, 0.8, facecolor=c["libre"], edgecolor="white", linewidth=0.6, zorder=5)
```

Dibuja el cuerpo principal del taxi.

### Cabina

```python
cabin = Rectangle((x0 - 0.5, y0 + 0.25), 1.0, 0.5, facecolor=c["cabina_libre"], edgecolor="white", linewidth=0.4, zorder=6)
```

Dibuja la parte superior del taxi.

### Ruedas

```python
rueda_iz = Circle((x0 - 0.65, y0 - 0.45), 0.22, facecolor="#222222", edgecolor="#888888", linewidth=0.5, zorder=7)
rueda_de = Circle((x0 + 0.65, y0 - 0.45), 0.22, facecolor="#222222", edgecolor="#888888", linewidth=0.5, zorder=7)
```

Dibujan las ruedas del taxi.

### Agregar al mapa

```python
ax.add_patch(body)
ax.add_patch(cabin)
ax.add_patch(rueda_iz)
ax.add_patch(rueda_de)
```

Estas líneas agregan las piezas del taxi al mapa.

### Guardar referencias

```python
taxi["body"] = body
taxi["cabin"] = cabin
taxi["rueda_iz"] = rueda_iz
taxi["rueda_de"] = rueda_de
```

Se guardan las piezas dentro del diccionario del taxi para poder moverlas después.

---

## 17. Crear todos los taxis visuales

```python
for taxi in taxis:
    crear_taxi_visual(taxi)
```

Este ciclo recorre todos los taxis y crea su representación visual.

---

## 18. Función `mover_taxi_visual(taxi, x, y)`

```python
def mover_taxi_visual(taxi, x, y):
```

Esta función mueve todas las piezas visuales del taxi a una nueva posición.

También cambia los colores dependiendo del estado del taxi.

### Cambio de color

Si el taxi está disponible:

```python
taxi["body"].set_facecolor(c["libre"])
taxi["cabin"].set_facecolor(c["cabina_libre"])
```

Si el taxi está ocupado:

```python
taxi["body"].set_facecolor(c["ocupado"])
taxi["cabin"].set_facecolor(c["cabina_ocupado"])
```

### Mover carrocería

```python
taxi["body"].set_xy((x - 1.0, y - 0.4))
```

### Mover cabina

```python
taxi["cabin"].set_xy((x - 0.5, y + 0.25))
```

### Mover ruedas

```python
taxi["rueda_iz"].center = (x - 0.65, y - 0.45)
taxi["rueda_de"].center = (x + 0.65, y - 0.45)
```

La función mueve el taxi completo manteniendo juntas sus piezas.

---

## 19. Leyenda del mapa

```python
ax.legend([leyenda_verde, leyenda_amarillo, leyenda_ocupado], ["Taxi verde", "Taxi amarillo", "Taxi ocupado"], loc="upper right")
```

La leyenda muestra qué representa cada color:

- Taxi verde.
- Taxi amarillo.
- Taxi ocupado.

---

## 20. Gráfica de barras

```python
categorias = ["Verdes\ndisponibles", "Verdes\nocupados", "Amarillos\ndisponibles", "Amarillos\nocupados"]
valores_iniciales = [NUM_TAXIS_VERDES, 0, NUM_TAXIS_AMARILLOS, 0]
colores_barras = ["green", "limegreen", "gold", "orange"]

barras = ax_grafica.bar(categorias, valores_iniciales, color=colores_barras)
```

La gráfica muestra en tiempo real:

1. Taxis verdes disponibles.
2. Taxis verdes ocupados.
3. Taxis amarillos disponibles.
4. Taxis amarillos ocupados.

Al inicio, todos los taxis están disponibles, por eso los valores son:

```python
[NUM_TAXIS_VERDES, 0, NUM_TAXIS_AMARILLOS, 0]
```

---

## 21. Configuración de la gráfica

```python
ax_grafica.set_ylim(0, max(NUM_TAXIS_VERDES, NUM_TAXIS_AMARILLOS) + 5)
ax_grafica.set_ylabel("Cantidad de taxis")
ax_grafica.set_title("Estado actual de taxis")
ax_grafica.grid(axis="y", alpha=0.3)
```

### Explicación

| Línea | Función |
|---|---|
| `set_ylim(...)` | Define el límite vertical de la gráfica. |
| `set_ylabel(...)` | Coloca el nombre del eje Y. |
| `set_title(...)` | Coloca el título de la gráfica. |
| `grid(...)` | Activa líneas guía horizontales. |

---

## 22. Textos encima de las barras

```python
textos_barras = []

for barra in barras:
    texto = ax_grafica.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.5, str(int(barra.get_height())), ha="center", fontweight="bold")
    textos_barras.append(texto)
```

Este bloque coloca un número encima de cada barra.

Ejemplo:

Si hay 20 taxis verdes disponibles, se mostrará el número `20` encima de la barra correspondiente.

---

## 23. Función `contar_taxis()`

```python
def contar_taxis():
```

Esta función cuenta cuántos taxis hay en cada categoría:

- Verdes disponibles.
- Verdes ocupados.
- Amarillos disponibles.
- Amarillos ocupados.

Al final devuelve cuatro valores:

```python
return verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu
```

Estos valores se usan para actualizar la gráfica de barras.

---

## 24. Función `update(frame)`

```python
def update(frame):
```

Esta es la función principal de la animación.

Se ejecuta una vez por cada frame.

### Avanzar la simulación

```python
if env.now < TIEMPO_SIMULACION:
    env.run(until=min(env.now + PASO_SIMULACION, TIEMPO_SIMULACION))
```

Esta parte avanza el reloj de SimPy.

Como `PASO_SIMULACION = 1`, cada frame avanza 1 minuto simulado.

### Actualizar cada taxi

```python
for taxi in taxis:
```

Se recorre la lista de taxis.

Si el taxi está disponible, se coloca en su sitio:

```python
x = taxi["sitio_x"]
y = taxi["sitio_y"]
```

Si está ocupado, se calcula su posición en la ruta:

```python
progreso = env.now * taxi["velocidad"] + taxi["offset"]
x, y = posicion_en_ruta(progreso)
```

Luego se mueve visualmente:

```python
mover_taxi_visual(taxi, x, y)
```

### Actualizar gráfica

```python
verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu = contar_taxis()
valores_barras = [verdes_disp, verdes_ocu, amarillos_disp, amarillos_ocu]
```

Se cuentan los taxis y se actualizan los valores de las barras.

```python
for barra, valor, texto in zip(barras, valores_barras, textos_barras):
    barra.set_height(valor)
    texto.set_y(valor + 0.5)
    texto.set_text(str(valor))
```

Cada barra cambia de altura y el texto superior se actualiza.

### Actualizar título del mapa

```python
ax.set_title(f"SITIOS DE TAXIS TEPOSCOLULA | Hora: {formato_hora(env.now)}", fontweight="bold")
```

El título muestra la hora simulada actual.

---

## 25. Crear la animación

```python
ani = FuncAnimation(fig, update, frames=TIEMPO_SIMULACION, interval=80, blit=False)
```

Esta línea crea la animación.

### Parámetros

| Parámetro | Descripción |
|---|---|
| `fig` | Figura principal que contiene el mapa y la gráfica. |
| `update` | Función que se ejecuta en cada frame. |
| `frames=TIEMPO_SIMULACION` | Cantidad de frames de la animación. |
| `interval=80` | Tiempo entre frames en milisegundos. |
| `blit=False` | Redibuja la figura completa en cada frame. |

---

## 26. Mostrar la simulación

```python
plt.tight_layout()
plt.show()
```

`plt.tight_layout()` acomoda los elementos para que no se encimen.

`plt.show()` abre la ventana donde se ve la simulación animada.

---

## Flujo general del programa

El programa sigue este orden:

1. Importa las librerías.
2. Define la cantidad de taxis y duración de la simulación.
3. Crea la ventana con mapa y gráfica.
4. Dibuja el fondo del mapa.
5. Define la ruta por donde se moverán los taxis ocupados.
6. Crea los taxis verdes y amarillos.
7. Crea un proceso de SimPy para cada taxi.
8. Dibuja cada taxi como vehículo con carrocería, cabina y ruedas.
9. Crea la gráfica de barras.
10. Inicia la animación.
11. En cada frame:
    - Avanza el tiempo simulado.
    - Cambia el estado de los taxis.
    - Mueve los taxis ocupados.
    - Mantiene los taxis disponibles en su sitio.
    - Actualiza la gráfica de barras.
    - Actualiza la hora en el título.

---

## Estados de los taxis

Cada taxi puede estar en dos estados:

| Estado | Significado visual |
|---|---|
| `disponible` | El taxi se queda estacionado en su sitio. |
| `ocupado` | El taxi se mueve por la ruta. |

Cuando cambia de estado, también puede cambiar de color para hacerlo más fácil de identificar.

---

## Relación entre SimPy y Matplotlib

El proyecto combina dos partes:

### SimPy

Se encarga de la lógica:

- Cuánto tiempo espera un taxi.
- Cuándo se ocupa.
- Cuánto dura un viaje.
- Cuándo se libera.

### Matplotlib

Se encarga de lo visual:

- Dibuja el mapa.
- Dibuja los taxis.
- Dibuja la gráfica.
- Actualiza la animación.

La conexión ocurre dentro de la función `update()`:

```python
env.run(until=min(env.now + PASO_SIMULACION, TIEMPO_SIMULACION))
```

En cada frame, Matplotlib llama a `update()`, y dentro de esa función SimPy avanza el tiempo de la simulación.

---

## Resumen final

Este código crea una simulación visual de taxis donde:

- Hay taxis verdes y amarillos.
- Los taxis disponibles permanecen en su sitio.
- Los taxis ocupados se mueven por una ruta.
- Cada taxi tiene tiempos aleatorios de espera y viaje.
- Una gráfica muestra cuántos taxis están disponibles u ocupados.
- La hora simulada avanza desde las 8:00 AM durante 480 minutos.

En pocas palabras, SimPy controla la vida secreta de los taxis, mientras Matplotlib pinta la pequeña ciudad en movimiento.
