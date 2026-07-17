import pygame

# --------------------------------
# Constantos
# --------------------------------
BASE_W, BASE_H = 700, 500
ANCHO_PANTALLA, ALTO_PANTALLA = BASE_W, BASE_H

corriendo = True

# ---------------------------------------------------------------------------
# Scale helpers
# ---------------------------------------------------------------------------

def sx():
    """Horizontal scale: screen / design."""
    return ANCHO_PANTALLA / BASE_W

def sy():
    """Vertical scale: screen / design."""
    return ALTO_PANTALLA / BASE_H

def sp(px, py):
    """Scale a design-space (x, y) point to screen pixels."""
    return int(px * sx()), int(py * sy())

def sw(w):
    return int(w * sx())

def sh(h):
    return int(h * sy())


# ------------------------------------------
# UI Rects
# ------------------------------------------
rect_salida = pygame.Rect(sw(633), sh(18), sw(41), sh(43))



# ---------------------------------------
# Recursos
# ---------------------------------------
class Recursos:
    def __init__(self):
        
        def cargar_imagen(ruta, tamanio=None, alfa=False):
            img = pygame.image.load(ruta).convert_alpha() if alfa else pygame.image.load(f"launch assets/{ruta}.png")
            return pygame.transform.scale(img, tamanio) if tamanio else img
        

        self.menu = cargar_imagen("menu", (ANCHO_PANTALLA, ALTO_PANTALLA))
        

# ---------------------------------------
# Sonidos
# ---------------------------------------
class Sonidos:
    def __init__(self):
        self._mixer_available = pygame.mixer.get_init() is not None

        if self._mixer_available:
            try:
                pygame.mixer.music.load("musics/light music.mp3")
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(0.25)
            except Exception:
                self._mixer_available = False


# ------------------------------------
# Estado
# ------------------------------------
class Estado:
    def __init__(self):
        self.sala = "menu"




# ------------------------------------
# Renderizador
# ------------------------------------
class Renderizador:
    def __init__(self, superficie: pygame.Surface, recursos: Recursos):
        self.superficie, self.recursos = superficie, recursos
        self.fuente = pygame.font.Font(None, sh(28))


    def _texto(self, texto, color=(0, 0, 0)):
        return self.fuente.render(texto, True, color)

    def dibujar_menu(self):
        s, r = self.superficie, self.recursos
        s.blit(r.menu, (0, 0))


# -------------------------------------------
# Entrada
# -------------------------------------------
class Entrada:
    def click(self, pos, estado: Estado, sonidos: Sonidos):
        if estado.sala == "menu": self._click_menu(pos, estado, sonidos)
    

    def _click_menu(self, pos, estado, sonidos):
        global corriendo
        if rect_salida.collidepoint(pos):
            corriendo = False


  
# -----------------------------------------
# Prinicipal
# -----------------------------------------
def prinicipal():
    global corriendo
    pygame.init()
    pygame.font.init()
    try:
        pygame.mixer.init()
    except Exception:
        pass


    pantalla = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
    pygame.display.set_caption("La Granja De Seda")
    
    reloj = pygame.time.Clock()
    # --------------------------
    recursos = Recursos()
    sonidos = Sonidos()
    estado = Estado()
    renderizador = Renderizador(pantalla, recursos)
    entrada = Entrada()


    # --------------------------
    while corriendo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                print(evento.pos) #<<<---------------------------
                entrada.click(evento.pos, estado, sonidos)



        # -------
        # Dibujar --------------------------------------------
        # -------
        if estado.sala == "menu": renderizador.dibujar_menu()


        reloj.tick(30)
        pygame.display.update()


if __name__ == "__main__":
    prinicipal()
                