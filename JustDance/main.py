import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

# --- Configuración ---
ANCHO, ALTO = 800, 600
FPS = 60
VENTANA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Just Dance - Makey Makey")

BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS = (40, 40, 40)

FUENTE = pygame.font.SysFont("arial", 28)
clock = pygame.time.Clock()

# --- Cargar imágenes PNG / GIF ---
def cargar_imagen(ruta):
    img = pygame.image.load(ruta).convert_alpha()
    return img

# Flechas
arrow_images = {
    "left": {
        "idle": cargar_imagen("Izquierda1.png"),
        "press": cargar_imagen("Izquierda2.png"),
    },
    "right": {
        "idle": cargar_imagen("Derecha1.png"),
        "press": cargar_imagen("Derecha2.png"),
    },
    "up": {
        "idle": cargar_imagen("Arriba1.png"),
        "press": cargar_imagen("Arriba2.png"),
    },
    "down": {
        "idle": cargar_imagen("Abajo1.png"),
        "press": cargar_imagen("Abajo2.png"),
    },
}

# --- Canciones ---
SONGS = [
    {
        "name": "Golden Palms",
        "file": "Golden_Palms.mp3",
        "dance": "Dance1.gif",
        "steps": []
    },
    {
        "name": "The Grey Room",
        "file": "The_Grey_Room.mp3",
        "dance": "Dance2.gif",
        "steps": []
    },
]

# Coreografía base de ejemplo (puedes ajustar)
SONGS[0]["steps"] = [
    (1.0, "left"), (1.8, "down"), (2.6, "right"), (3.4, "up"),
    (4.2, "left"), (5.0, "down"), (5.8, "right"), (6.6, "up"),
]

SONGS[1]["steps"] = [
    (1.0, "up"), (1.8, "right"), (2.6, "down"), (3.4, "left"),
    (4.2, "up"), (5.0, "right"), (5.8, "down"), (6.6, "left"),
]

# --- Posiciones ---
LANES = {
    "left": ANCHO // 2 - 96,
    "down": ANCHO // 2 - 32,
    "up":   ANCHO // 2 + 32,
    "right": ANCHO // 2 + 96,
}
HIT_LINE_Y = ALTO - 120
SPEED = 250
SPAWN_ADELANTO = 1.8
RANDOM_INTERVAL = 0.9

pressed_state = {
    "left": {"active": False, "timer": 0.0},
    "right": {"active": False, "timer": 0.0},
    "up": {"active": False, "timer": 0.0},
    "down": {"active": False, "timer": 0.0},
}

# --- Clase Flecha ---
class Flecha:
    def __init__(self, direction, impact_time):
        self.direction = direction
        self.x = LANES[direction]
        self.y = HIT_LINE_Y - SPEED * SPAWN_ADELANTO
        self.impact_time = impact_time
        self.hit = False
        self.missed = False

    def update(self, dt):
        self.y += SPEED * dt
        if self.y > ALTO:
            self.missed = True

    def draw(self, surface):
        img = arrow_images[self.direction]["idle"]
        rect = img.get_rect(center=(self.x, self.y))
        surface.blit(img, rect)

# --- Utilidades ---
def dibujar_texto(v, txt, x, y, color=BLANCO, centro=True):
    surf = FUENTE.render(txt, True, color)
    rect = surf.get_rect()
    if centro:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    v.blit(surf, rect)

# --- Menú principal ---
def menu_principal():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    juego(SONGS[0])
                if event.key == pygame.K_2:
                    juego(SONGS[1])

        VENTANA.fill(GRIS)
        dibujar_texto(VENTANA, "Just Dance - Makey Makey", ANCHO//2, 80)
        dibujar_texto(VENTANA, "Selecciona una canción:", ANCHO//2, 160)
        dibujar_texto(VENTANA, "1 - Golden Palms", ANCHO//2, 240)
        dibujar_texto(VENTANA, "2 - The Grey Room", ANCHO//2, 280)
        dibujar_texto(VENTANA, "Usa las flechas / Makey Makey", ANCHO//2, 360)

        pygame.display.flip()
        clock.tick(FPS)

# --- Juego principal ---
def juego(song):
    # Reset estados de flechas
    for d in pressed_state:
        pressed_state[d]["active"] = False
        pressed_state[d]["timer"] = 0.0

    # Cargar pista de baile (GIF como fondo/pantalla)
    dance_img = cargar_imagen(song["dance"])
    # Escalamos la "pantalla" a un rectángulo tipo 16:9
    dance_rect = pygame.Rect(100, 60, 600, 260)
    dance_img_scaled = pygame.transform.smoothscale(dance_img, (dance_rect.width, dance_rect.height))

    # Cargar música
    pygame.mixer.music.load(song["file"])
    pasos = song["steps"]
    pasos_lanzados = [False] * len(pasos)
    flechas = []

    puntaje = 0
    combo = 0
    last_random_spawn = 0.0

    pygame.mixer.music.play()
    start_ticks = pygame.time.get_ticks()
    running = True

    while running:
        dt = clock.tick(FPS) / 1000.0

        # Eventos
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop(); pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.mixer.music.stop(); running = False

                direction = None
                if event.key == pygame.K_LEFT: direction = "left"
                elif event.key == pygame.K_RIGHT: direction = "right"
                elif event.key == pygame.K_UP: direction = "up"
                elif event.key == pygame.K_DOWN: direction = "down"

                if direction:
                    pressed_state[direction]["active"] = True
                    pressed_state[direction]["timer"] = 0.5

                    best_arrow = None
                    best_dist = 9999
                    for flecha in flechas:
                        if flecha.direction == direction and not flecha.hit:
                            dist = abs(flecha.y - HIT_LINE_Y)
                            if dist < best_dist:
                                best_arrow = flecha
                                best_dist = dist

                    if best_arrow and best_dist < 40:
                        best_arrow.hit = True
                        combo += 1
                        puntaje += 100 * combo
                    else:
                        combo = 0

        # Actualizar estado visual de flechas fijas
        for d in pressed_state:
            if pressed_state[d]["active"]:
                pressed_state[d]["timer"] -= dt
                if pressed_state[d]["timer"] <= 0:
                    pressed_state[d]["active"] = False

        current_time = (pygame.time.get_ticks() - start_ticks) / 1000.0

        # Lanzar coreografía predefinida
        for i, (t, d) in enumerate(pasos):
            if not pasos_lanzados[i] and current_time >= t - SPAWN_ADELANTO:
                flechas.append(Flecha(d, t))
                pasos_lanzados[i] = True

        # Lanzar flechas aleatorias durante toda la canción
        if current_time - last_random_spawn >= RANDOM_INTERVAL:
            d = random.choice(["up", "down", "left", "right"])
            flechas.append(Flecha(d, current_time + SPAWN_ADELANTO))
            last_random_spawn = current_time

        # Actualizar flechas
        for f in flechas:
            if not f.hit:
                f.update(dt)

        flechas = [f for f in flechas if not (f.hit or f.missed)]

        # --- DIBUJAR ---
        VENTANA.fill(NEGRO)

        # Marco de la "pantalla" (tipo TV)
        pygame.draw.rect(VENTANA, BLANCO, dance_rect, border_radius=20)
        inner_rect = dance_rect.inflate(-8, -8)
        pygame.draw.rect(VENTANA, NEGRO, inner_rect, border_radius=16)
        # Imagen de baile dentro de la "pantalla"
        VENTANA.blit(dance_img_scaled, inner_rect.topleft)

        # Línea de impacto
        pygame.draw.line(
            VENTANA, BLANCO,
            (ANCHO//2 - 140, HIT_LINE_Y),
            (ANCHO//2 + 140, HIT_LINE_Y),
            3
        )

        # Flechas fijas (zona de impacto)
        for d, x in LANES.items():
            img = arrow_images[d]["press" if pressed_state[d]["active"] else "idle"]
            rect = img.get_rect(center=(x, HIT_LINE_Y))
            VENTANA.blit(img, rect)

        # Flechas que caen
        for f in flechas:
            f.draw(VENTANA)

        # HUD
        dibujar_texto(VENTANA, song["name"], 20, 20, BLANCO, centro=False)
        dibujar_texto(VENTANA, f"Puntaje: {puntaje}", 20, 60, BLANCO, centro=False)
        dibujar_texto(VENTANA, f"Combo: {combo}", 20, 100, BLANCO, centro=False)
        dibujar_texto(VENTANA, "ESC para regresar al menú", 20, 140, BLANCO, centro=False)

        # Fin de canción
        if not pygame.mixer.music.get_busy() and current_time > 2:
            running = False

        pygame.display.flip()

    pygame.mixer.music.stop()


if __name__ == "__main__":
    menu_principal()
