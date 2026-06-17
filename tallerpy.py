import pygame
import time
import math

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



#---------------------------------------------------------------------------------
#constantos
#---------------------------------------------------------------------------------
CALDERA_TIEMPO1 = 600
CALDERA_ESP1 = 120
UPCOSTA1 = 500

#---------------------------------------------------------------------------
#get_caltime
#---------------------------------------------------------------------------
def get_caltime(lleno_en, tiempo, esp):
    if lleno_en is None: return "Is Not Cooking"
    nes = (lleno_en + tiempo) - time.time()
    if nes >= 0: 
        mins = int(nes // 60)
        secs = int(nes % 60)
        return f"{mins:02}:{secs:02} Until Cook"
    else: 
        nes = (lleno_en + tiempo + esp) - time.time()
        mins = int(nes // 60)
        secs = int(nes % 60)
        return f"{mins:02}:{secs:02} Until Burn!"


# ---------------------------------------------------------------------------
# Taller box dimensions (scaled from design values)
# ---------------------------------------------------------------------------
_CAJA_W_BASE = 140
_CAJA_H_BASE = 120

_CALDERA_W_BASE = 280
_CALDERA_H_BASE = 200
_HORNO_W_BASE = 180
_HORNO_H_BASE = 160
CALDERA_X = 80
CALDERA_Y = 240

def get_caja_size():
    return sw(_CAJA_W_BASE), sh(_CAJA_H_BASE)


# Legacy names read by main.py for GestorRecursos image loading



def get_caldera_size():
    return sw(_CALDERA_W_BASE), sh(_CALDERA_H_BASE)
def get_horno_size():
    return sw(_HORNO_W_BASE), sh(_HORNO_H_BASE)



# Simple module-level properties accessed as tallerpy.CAJA_W / tallerpy.CAJA_H
# We keep them as functions that main.py calls, but also expose the base for
# the resource loader (images are loaded once at startup using current scale).
CAJA_W = _CAJA_W_BASE  # will be patched by init_scale()
CAJA_H = _CAJA_H_BASE  # will be patched by init_scale()

CALDERA_W = _CALDERA_W_BASE
CALDERA_H = _CALDERA_H_BASE
HORNO_W = _HORNO_W_BASE
HORNO_H = _HORNO_H_BASE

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
    CALDERA_H = sh(_CALDERA_H_BASE)
    HORNO_W = sw(_HORNO_W_BASE)
    HORNO_H = sh(_HORNO_H_BASE)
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
        hw, hh = get_horno_size()
        self.caldera = pygame.Rect(self.x, self.y, cw - sw(50), ch - sh(85))
        self.horno = pygame.Rect(sw(175), sh(375), sw(35), sh(35))
        self.upgrade = pygame.Rect(sw(152), sh(420), sw(90), sh(20))
        self.on = False
        self.lleno = False
        self.nivel = 1
        self.upcosta = UPCOSTA1
        self.tiempo = CALDERA_TIEMPO1
        self.tiempo_esp = CALDERA_ESP1
        self.lleno_en: float | None = None
        self.sonido_maduro_reproducido = False
        self.sonido_maturo_reproducido = False
    def actualizar(self, sonidos):
        if not self.lleno or self.lleno_en is None and not self.on:
            return
    
        pasa = time.time() - self.lleno_en
        if pasa >= self.tiempo + self.tiempo_esp:
            if not self.sonido_maturo_reproducido:
                sonidos.reproducir("burn")
                self.sonido_maturo_reproducido = True
            self.lleno = False
            self.on = False
            self.lleno_en = None
            self.sonido_maduro_reproducido = False
            self.sonido_maturo_reproducido = False
        elif pasa >= self.tiempo:
            if not self.sonido_maduro_reproducido:
                sonidos.reproducir("boiling")
                self.sonido_maduro_reproducido = True

    def dibujar(self, superficie, recursos, renderer):
        ren = renderer
        s = superficie        
        r = recursos
        uptext = f"{self.upcosta}$" if self.nivel < 3 else "MAX"
        s.blit(r.upgrade, (self.upgrade.x - sw(20), self.upgrade.y - sh(28)))
        s.blit(ren.fuente4.render(uptext, True, (0, 0, 0)), (self.upgrade.x + sw(37), self.upgrade.y + sh(4)))

        o = sw(50)
        oo = sh(55)
        fuenter = ren.fuente5
        tiemtext = fuenter.render((get_caltime(self.lleno_en, self.tiempo, self.tiempo_esp)), True, (0, 0, 0))
        s.blit(r.tiembar, (self.caldera.x, self.caldera.y - sh(135)))
        s.blit(tiemtext, (self.caldera.x + o, self.caldera.y - oo))

        b = sw(70)
        bb = sh(75)
        if not self.on:
            s.blit(r.horno_off, (self.horno.x - b, self.horno.y - bb))
        else:
            s.blit(r.horno_on, (self.horno.x - b, self.horno.y - bb))

        d = sw(24)
        dd = sh(43)
        if not self.lleno:
            if self.nivel == 1:
                s.blit(r.c1a, (self.caldera.x - d, self.caldera.y - dd))
            elif self.nivel == 2:
                s.blit(r.c2a, (self.caldera.x - d, self.caldera.y - dd))
            elif self.nivel == 3:
                s.blit(r.c3a, (self.caldera.x - d, self.caldera.y - dd))
        else:
            if self.nivel == 1:
                s.blit(r.c1b, (self.caldera.x - d, self.caldera.y - dd))
            elif self.nivel == 2:
                s.blit(r.c2b, (self.caldera.x - d, self.caldera.y - dd))
            elif self.nivel == 3:
                s.blit(r.c3b, (self.caldera.x - d, self.caldera.y - dd))
                
        

        





            
            
        
        
