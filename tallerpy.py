import pygame

# ---------------------------------------------------------------------------
# Base design resolution (original authoring resolution)
# ---------------------------------------------------------------------------
BASE_W, BASE_H = 950, 730

# These are set by main.py after pygame.display.set_mode() is called.
# tallerpy reads them to scale all positions and sizes.
ANCHO_PANTALLA = BASE_W
ALTO_PANTALLA  = BASE_H


def _sx():
    """Horizontal scale factor: actual width / design width."""
    return ANCHO_PANTALLA / BASE_W


def _sy():
    """Vertical scale factor: actual height / design height."""
    return ALTO_PANTALLA / BASE_H


def s(px, py):
    """Scale a (x, y) design-space point to screen space."""
    return int(px * _sx()), int(py * _sy())


def sw(w):
    """Scale a width value."""
    return int(w * _sx())


def sh(h):
    """Scale a height value."""
    return int(h * _sy())


# ---------------------------------------------------------------------------
# Taller box dimensions (scaled from design values)
# ---------------------------------------------------------------------------
_CAJA_W_BASE = 140
_CAJA_H_BASE = 120

_CALDERA_W_BASE = 200
_CALDERA_H_SCALE = 160


def get_caja_size():
    return sw(_CAJA_W_BASE), sh(_CAJA_H_BASE)


# Legacy names read by main.py for GestorRecursos image loading



def get_caldera_size():
    return sw(_CALDERA_W_BASE), sh(_CALDERA_H_BASE)




# Simple module-level properties accessed as tallerpy.CAJA_W / tallerpy.CAJA_H
# We keep them as functions that main.py calls, but also expose the base for
# the resource loader (images are loaded once at startup using current scale).
CAJA_W = _CAJA_W_BASE  # will be patched by init_scale()
CAJA_H = _CAJA_H_BASE  # will be patched by init_scale()

CALDERA_W = _CAJA_W_BASE
CALDERA_H = _CALDERA_H_BASE

# ---------------------------------------------------------------------------
# Taller grid (design-space constants)
# ---------------------------------------------------------------------------
_ORIGEN_X_BASE  = 5
_ORIGEN_Y_BASE  = 500
_ESPACIO_X_BASE = 135
_ESPACIO_Y_BASE = 90
CAJAS_POR_FILA  = 7
TOTAL_SLOTS_TALLER = 14


def posicion_caja_taller(indice):
    col = indice % CAJAS_POR_FILA
    fila = indice // CAJAS_POR_FILA
    x = int((_ORIGEN_X_BASE + col * _ESPACIO_X_BASE) * _sx())
    y = int((_ORIGEN_Y_BASE + fila * _ESPACIO_Y_BASE) * _sy())
    return x, y


def get_slots():
    return [posicion_caja_taller(i) for i in range(TOTAL_SLOTS_TALLER)]


# Kept for backward-compat; rebuilt after init_scale()
SLOTS_CAJA_TALLER = [posicion_caja_taller(i) for i in range(TOTAL_SLOTS_TALLER)]


def init_scale(ancho, alto):
    """Call this once after pygame.display.set_mode() to lock in the scale."""
    global ANCHO_PANTALLA, ALTO_PANTALLA, CAJA_W, CAJA_H, SLOTS_CAJA_TALLER
    ANCHO_PANTALLA    = ancho
    ALTO_PANTALLA     = alto
    CAJA_W            = sw(_CAJA_W_BASE)
    CAJA_H            = sh(_CAJA_H_BASE)
    CALDERA_W = sw(_CALDERA_W_BASE)
    CALDERA_H = sh(_CALDERA_W_BASE)
    SLOTS_CAJA_TALLER = [posicion_caja_taller(i) for i in range(TOTAL_SLOTS_TALLER)]



##########################################
#Clases
#########################################

class Caja:
    def __init__(self, x, y, count, slot=0):
        self.x    = x
        self.y    = y
        self.count = count
        self.slot  = slot
        cw, ch    = get_caja_size()
        self.rect = pygame.Rect(self.x, self.y, cw, ch)
        self.arrastrando = False

    def dibujar(self, superficie, recursos):
        if self.count > 5:
            superficie.blit(recursos.caja,  (self.rect.x, self.rect.y))
        else:
            superficie.blit(recursos.caja1, (self.rect.x, self.rect.y))

class Caldera:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        cw, ch = get_caldera_size()
        self.horno = pygame.Rect(self.x, self.y, cw, ch)
        self.on = False
        self.lleno = False
        self.nivel = 1
        self.upcosta = 500
        self.tiempo = 600
        self.tiempo_esp = 120
    def actualizar(self, sonidos):
        if self.nivel == 2:
            self.tiempo = self.tiempo / 1.5
            self.tiempo_esp = 3 * self.tiempo_esp 
            self.upcosta = 2 * self.upcosta
        elif self.nivel == 3:
            self.tiempo = self.tiempo / 2
            self.tiempo_esp = 2 * self.tiempo_esp
    def dibujar_horno(self, superficie, recursos):
        s = superficie
        r = recursos
        if not self.on:
            s.blit(r.horno_off, (self.x, self.y))
        else:
            s.blit(r.horno_on, (self.x, self.y))
            

        





            
            
        
        
