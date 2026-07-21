import pygame
import json
import os
import time
import sys
import traceback
import logging
from pydir import tallerpy
from pydir import exportpy as ex

# ---------------------------------------------------------------------------
# Logging: the exe is built with console=False, so sys.stdout/sys.stderr are
# None at runtime. Any print() or file=sys.stderr call would raise
# AttributeError and crash the game loop. Log to a file instead.
# ---------------------------------------------------------------------------
logging.basicConfig(
    filename="crash.log",
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
)

# ---------------------------------------------------------------------------
# Heartbeat: overwrites heartbeat.log with the name of the last checkpoint
# reached, flushed to disk immediately. If the game freezes, whatever is in
# this file when you force-close it tells us exactly which section hung,
# since a real hang never reaches the next checkpoint to overwrite it.
# ---------------------------------------------------------------------------
_HEARTBEAT_PATH = "heartbeat.log"

def _heartbeat(tag):
    try:
        with open(_HEARTBEAT_PATH, "w", encoding="utf-8") as _hb:
            _hb.write(f"{time.time()} {tag}\n")
            _hb.flush()
            os.fsync(_hb.fileno())
    except Exception:
        pass

# ---------------------------------------------------------------------------
# Base design resolution — all pixel constants were authored at this size.
# Change ANCHO_PANTALLA / ALTO_PANTALLA to run at a different resolution;
# everything scales automatically.
# ---------------------------------------------------------------------------
corriendo = True

BASE_W, BASE_H = 950, 730

RESOLUCIONES = [(950, 730), (1024, 768), (1152, 864), (1920, 1080)]
ANCHO_PANTALLA, ALTO_PANTALLA = 950, 730
FPS = 15
ARCH = "guardado"

def _ruta_guardado():
    """Recomputed from ARCH each time, so changing ARCH at runtime
    (e.g. from the launcher) actually points at a different save file."""
    return "saves/" + ARCH + ".json"

# --------------------------------------------------------------------------
# Languages
# --------------------------------------------------------------------------
with open("languages/languages.json", "r", encoding="utf-8-sig") as f:
    f = json.load(f)
Eng = f["Eng"]; Esp = f["Esp"]; Han = f["Han"]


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
    
def pct(fx, fy):
    """Position as fraction of screen: pct(0.5, 0.5) → centre."""
    return int(fx * ANCHO_PANTALLA), int(fy * ALTO_PANTALLA)

def pct_rect(fx, fy, fw, fh):
    """pygame.Rect from fractions of screen size."""
    return pygame.Rect(
        int(fx * ANCHO_PANTALLA),
        int(fy * ALTO_PANTALLA),
        int(fw * ANCHO_PANTALLA),
        int(fh * ALTO_PANTALLA),
    )

# ---------------------------------------------------------------------------
# Timing / game-logic constants (unchanged)
# ---------------------------------------------------------------------------
CRECER_ETAPA1 = 60
CRECER_ETAPA2 = 300
CRECER_MADURO = 600

GRECER_ESTAPA1 = 600
GRECER_ESTAPA2 = 3600
GRECER_ESTAPA3 = 7200
GRECER_MADURO  = 10800

ALIMENTAR_REDUCCION = 25

TASA1  = 0.027
TASA2  = 0.055
TASA3  = 0.111
LIMITE = 0.111

PRECIO_SEMILLA     = 2
PRECIO_VENTA_HOJA  = 1
PRECIO_GUSANO      = 20
MAX_SEMILLAS       = 14
MAX_CAJAS          = 30
MAX_HOJAS          = 27
MAX_GUSANOS        = 20
PRECIO_CAPULLO     = 6
COSTO_BASE_TALLER  = 15
PRECIO_TALLER_POR_CAJA = 3
COLOR_PRECIO = 8


CALDERA_TIEMPO2 = 360
CALDERA_TIEMPO3 = 120
CALDERA_ESP2 = 360
CALDERA_ESP3 = 720
UPCOSTA2 = 1000

# ---------------------------------------------------------------------------
# Worm sprite size  (scale from design values)
# ---------------------------------------------------------------------------
_WORMSIZEX_BASE, _WORMSIZEY_BASE = 167, 140

def get_worm_size():
    return sw(_WORMSIZEX_BASE), sh(_WORMSIZEY_BASE)

# ---------------------------------------------------------------------------
# Grid layout constants (design-space; scaled at runtime via sp / sw / sh)
# ---------------------------------------------------------------------------

TIX, TIY = sp(610, 565)
TIW, TIH = sp(320, 200)
XTI, YTI = sp(655, 655)

COLS_PARCELAS, FILAS_PARCELAS = 4, 6
_ORIGEN_X_PARCELA, _ORIGEN_Y_PARCELA = 105, 165
_ESPACIO_X_PARCELA, _ESPACIO_Y_PARCELA = 71, 74

_ORIGEN_X_SEMILLA, _ORIGEN_Y_SEMILLA = 460, 205
_ESPACIO_X_SEMILLA, _ESPACIO_Y_SEMILLA = 45, 50

_ORIGEN_X_CAJA, _ORIGEN_Y_CAJA = 460, 370
_ESPACIO_X_CAJA, _ESPACIO_Y_CAJA = 50, 50

_ORIGEN_X_HOJAS, _ORIGEN_Y_HOJAS = 100, 160
_ESPACIO_X_HOJAS, _ESPACIO_Y_HOJAS = 40, 40
HOJAS_POR_COL = 9

# Worm home positions in design space
_POSICIONES_GUSANO_BASE = [
    (275, 158), (380, 158), (480, 158), (580, 158), (685, 158),
    (275, 260), (380, 260), (480, 260), (580, 260), (685, 260),
    (275, 365), (380, 365), (480, 365), (580, 365), (685, 365),
    (275, 470), (380, 470), (480, 470), (580, 473), (682, 473),
]

_TIJERAS_INICIO_BASE = (810, 60)

# Scaled versions (rebuilt after display init)
POSICIONES_GUSANO = _POSICIONES_GUSANO_BASE  # patched below
TIJERAS_INICIO    = _TIJERAS_INICIO_BASE      # patched below

# Scaled origin/spacing (computed once after display init)
ORIGEN_X_PARCELA  = _ORIGEN_X_PARCELA
ORIGEN_Y_PARCELA  = _ORIGEN_Y_PARCELA
ESPACIO_X_PARCELA = _ESPACIO_X_PARCELA
ESPACIO_Y_PARCELA = _ESPACIO_Y_PARCELA

ORIGEN_X_SEMILLA  = _ORIGEN_X_SEMILLA
ORIGEN_Y_SEMILLA  = _ORIGEN_Y_SEMILLA
ESPACIO_X_SEMILLA = _ESPACIO_X_SEMILLA
ESPACIO_Y_SEMILLA = _ESPACIO_Y_SEMILLA

ORIGEN_X_CAJA  = _ORIGEN_X_CAJA
ORIGEN_Y_CAJA  = _ORIGEN_Y_CAJA
ESPACIO_X_CAJA = _ESPACIO_X_CAJA
ESPACIO_Y_CAJA = _ESPACIO_Y_CAJA

ORIGEN_X_HOJAS  = _ORIGEN_X_HOJAS
ORIGEN_Y_HOJAS  = _ORIGEN_Y_HOJAS
ESPACIO_X_HOJAS = _ESPACIO_X_HOJAS
ESPACIO_Y_HOJAS = _ESPACIO_Y_HOJAS


def _rebuild_scaled_constants():
    """Re-compute all runtime-scaled constants after the display is set up."""
    global POSICIONES_GUSANO, TIJERAS_INICIO
    global ORIGEN_X_PARCELA, ORIGEN_Y_PARCELA, ESPACIO_X_PARCELA, ESPACIO_Y_PARCELA
    global ORIGEN_X_SEMILLA, ORIGEN_Y_SEMILLA, ESPACIO_X_SEMILLA, ESPACIO_Y_SEMILLA
    global ORIGEN_X_CAJA,    ORIGEN_Y_CAJA,    ESPACIO_X_CAJA,    ESPACIO_Y_CAJA
    global ORIGEN_X_HOJAS,   ORIGEN_Y_HOJAS,   ESPACIO_X_HOJAS,   ESPACIO_Y_HOJAS

    POSICIONES_GUSANO = [sp(x, y) for x, y in _POSICIONES_GUSANO_BASE]
    TIJERAS_INICIO    = sp(*_TIJERAS_INICIO_BASE)

    ORIGEN_X_PARCELA  = sw(_ORIGEN_X_PARCELA)
    ORIGEN_Y_PARCELA  = sh(_ORIGEN_Y_PARCELA)
    ESPACIO_X_PARCELA = sw(_ESPACIO_X_PARCELA)
    ESPACIO_Y_PARCELA = sh(_ESPACIO_Y_PARCELA)

    ORIGEN_X_SEMILLA  = sw(_ORIGEN_X_SEMILLA)
    ORIGEN_Y_SEMILLA  = sh(_ORIGEN_Y_SEMILLA)
    ESPACIO_X_SEMILLA = sw(_ESPACIO_X_SEMILLA)
    ESPACIO_Y_SEMILLA = sh(_ESPACIO_Y_SEMILLA)

    ORIGEN_X_CAJA  = sw(_ORIGEN_X_CAJA)
    ORIGEN_Y_CAJA  = sh(_ORIGEN_Y_CAJA)
    ESPACIO_X_CAJA = sw(_ESPACIO_X_CAJA)
    ESPACIO_Y_CAJA = sh(_ESPACIO_Y_CAJA)

    ORIGEN_X_HOJAS  = sw(_ORIGEN_X_HOJAS)
    ORIGEN_Y_HOJAS  = sh(_ORIGEN_Y_HOJAS)
    ESPACIO_X_HOJAS = sw(_ESPACIO_X_HOJAS)
    ESPACIO_Y_HOJAS = sh(_ESPACIO_Y_HOJAS)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def posicion_grilla(indice, origen_x, origen_y, espacio_x, espacio_y, por_col):
    col  = indice // por_col
    fila = indice % por_col
    return origen_x + col * espacio_x, origen_y + fila * espacio_y


# ---------------------------------------------------------------------------
# Clases de dominio
# ---------------------------------------------------------------------------

class Parcela:
    """Espacio de tierra que puede sembrarse, crecer y cosecharse."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.etapa = 0
        self.sembrada = False
        self.sembrada_en: float | None = None
        self.sonido_maduro_reproducido = False
        self.arrastrando = False
        self.rect      = pygame.Rect(x, y, sw(25), sh(25))
        self.campo     = pygame.Rect(x, y, sw(55), sh(65))
        self.rect_caja = pygame.Rect(x, y, sw(40), sh(35))

    def actualizar(self, sonidos):
        if not self.sembrada or self.sembrada_en is None:
            return
        edad = time.time() - self.sembrada_en
        if edad > CRECER_ETAPA1 and self.etapa < 1:
            self.etapa = 1
        if edad > CRECER_ETAPA2 and self.etapa < 2:
            self.etapa = 2
        if edad > CRECER_MADURO and self.etapa < 3:
            self.etapa = 3
            if not self.sonido_maduro_reproducido:
                sonidos.reproducir("mature")
                self.sonido_maduro_reproducido = True

    def dibujar(self, superficie, recursos):
        if self.etapa == 0 and self.sembrada:
            superficie.blit(recursos.n0, (self.campo.x, self.campo.y))
        elif self.etapa == 1:
            superficie.blit(recursos.n1, (self.x, self.y - sh(5)))
        elif self.etapa == 2:
            superficie.blit(recursos.n2, (self.x - sw(20), self.y - sh(20)))
        elif self.etapa == 3:
            superficie.blit(recursos.n3, (self.x - sw(28), self.y - sh(45)))

    def dibujar_como_semilla(self, superficie, recursos):
        superficie.blit(recursos.semilla, (self.rect.x - sw(30), self.rect.y - sh(26)))

    def dibujar_como_caja(self, superficie, recursos):
        superficie.blit(recursos.hoja, (self.rect_caja.x - sw(10), self.rect_caja.y - sh(10)))

    def a_dict(self):
        return {
            "etapa": self.etapa,
            "sembrada": self.sembrada,
            "sembrada_en": self.sembrada_en,
            "sonido_maduro_reproducido": self.sonido_maduro_reproducido,
        }


class CajaHojas:
    """Hoja cosechada guardada en la habitación."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, sw(25), sh(25))
        self.arrastrando = False

    def dibujar(self, superficie, recursos):
        superficie.blit(recursos.hoja, (self.rect.x - sw(15), self.rect.y - sh(15)))


class Gusano:

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.edad  = 0
        self.sembrada_en: float | None = None
        self.sonido_maduro_reproducido = False
        self.arrastrando = False
        self.hambre = 50
        self.tasa   = 0
        self.salud  = 100
        self.vivo   = True
        self.capullo = False
        self.parcela = pygame.Rect(self.x, self.y, sw(95), sh(75))
        self.rect    = pygame.Rect(self.x, self.y, sw(95), sh(75))

    def actualizar(self, delta, sonidos):
        if self.sembrada_en is None or not self.vivo:
            return

        ed = time.time() - self.sembrada_en
        if ed > GRECER_ESTAPA1 and self.edad < 1:
            self.edad = 1
            self.tasa = TASA1
        if ed > GRECER_ESTAPA2 and self.edad < 2:
            self.edad = 2
            self.tasa = TASA2
        if ed > GRECER_ESTAPA3 and self.edad < 3:
            self.edad = 3
            self.tasa = TASA3
        if ed > GRECER_MADURO and self.edad < 4:
            self.edad = 4
            self.tasa = 0
            if not self.sonido_maduro_reproducido:
                sonidos.reproducir("wormer")
                self.sonido_maduro_reproducido = True

        if self.edad in (1, 2, 3):
            self.hambre = min(100, self.hambre + delta * self.tasa)
            if self.hambre >= 100:
                self.salud = max(0, self.salud - delta * LIMITE)
            if self.salud <= 0:
                self.vivo = False

        if self.edad == 4:
            self.capullo = True

    def alimentar(self):
        self.hambre = max(0, self.hambre - ALIMENTAR_REDUCCION)

    def dibujar(self, superficie, recursos):
        d  = self.rect.x - sw(39)
        dd = self.rect.y - sh(31)
        if self.vivo:
            if self.edad == 0:
                superficie.blit(recursos.g0, (d, dd))
            elif self.edad == 1:
                if self.hambre >= 80:
                    superficie.blit(recursos.g1a, (d, dd))
                elif self.hambre < 80 and self.hambre > 20:
                    superficie.blit(recursos.g1b, (d, dd))
                elif self.hambre <= 20:
                    superficie.blit(recursos.g1c, (d, dd))
            elif self.edad == 2:
                if self.hambre >= 80:
                    superficie.blit(recursos.g2a, (d, dd))
                elif self.hambre < 80 and self.hambre > 20:
                    superficie.blit(recursos.g2b, (d, dd))
                elif self.hambre <= 20:
                    superficie.blit(recursos.g1c, (d, dd))
            elif self.edad == 3:
                if self.hambre >= 80:
                    superficie.blit(recursos.g3a, (d, dd))
                elif self.hambre < 80 and self.hambre > 20:
                    superficie.blit(recursos.g3b, (d, dd))
                elif self.hambre <= 20:
                    superficie.blit(recursos.g1c, (d, dd))
            elif self.edad == 4:
                if self.salud <= 20:
                    superficie.blit(recursos.cap1, (d, dd))
                elif self.salud > 20 and self.salud < 80:
                    superficie.blit(recursos.cap2, (d, dd))
                elif self.salud >= 80:
                    superficie.blit(recursos.cap3, (d, dd))
        else:
            superficie.blit(recursos.muerto, (d, dd))



class Configs:
    def __init__(self):
        self.fpslist = []
        self.langlist = []

        for i in range(4):
            x = sw(530) + i * sw(40)
            y = sh(155)
            self.fpslist.append(self.Config(self, x, y, ((i + 1) * 15)))

        for i in range(3):
            x = sw(640)
            y = sh(200) + i * sw(30)
            if i == 0:
                lang = "English"
            elif i == 1:
                lang = "Espanol"
            elif i == 2:
                lang = "Hanyu"
            self.langlist.append(self.Config(self, x, y, lang))

    class Config:
        def __init__(self, mother, x, y, val):
            self.mother = mother
            self.x = x
            self.y = y
            self.on = False
            self.value = val

            self.rect = pygame.Rect(self.x, self.y, sw(15), sh(15))

        def dibujar(self, s, r, t):
            d, dd = sw(13), sh(12)
            if self.on:
                s.blit(r.este, (self.x - d, self.y - dd))
            else:
                s.blit(r.esteno, (self.x - d, self.y - dd))
            do = sw(20) if self in self.mother.fpslist else sw(70)
            s.blit(t(f"{self.value}", color=(0, 0, 0)), (self.x - do, self.y))
            
        def actualizar(self, estado):
            checkval = estado.fps if self in self.mother.fpslist else estado.lang
            self.on = True if self.value == checkval else False


# ---------------------------------------------------------------------------
# Gestor de recursos
# ---------------------------------------------------------------------------

class GestorRecursos:
    def __init__(self):

        def cargar_imagen(ruta, tamanio=None, alfa=False):
            img = pygame.image.load(ruta).convert_alpha() if alfa else pygame.image.load(ruta)
            return pygame.transform.scale(img, tamanio) if tamanio else img

        WW, WH = get_worm_size()
        CW, CH = tallerpy.CAJA_W, tallerpy.CAJA_H

        CAW, CAH = tallerpy.CALDERA_W, tallerpy.CALDERA_H
        HW, HH = tallerpy.HORNO_W, tallerpy.HORNO_H

        RU_W, RU_H = tallerpy.RUW, tallerpy.RUH
        R_W, R_H = tallerpy.RW, tallerpy.RH
        CE_W, CE_H = tallerpy.CEW, tallerpy.CEH

        COW, COH = tallerpy.COLOR_W, tallerpy.COLOR_H
        HIW, HIH = tallerpy.HIW, tallerpy.HIH
        CIW, CIH = tallerpy.CIW, tallerpy.CIH


        # UI button sprite size (scales with resolution)
        btn_w, btn_h = sw(200), sh(140)

        self.fondo           = cargar_imagen("assets/granja.png",     (ANCHO_PANTALLA, ALTO_PANTALLA))
        self.fondo_tienda    = cargar_imagen("assets/tienda.png",     (ANCHO_PANTALLA, ALTO_PANTALLA))
        self.fondo_habitacion= cargar_imagen("assets/habitacion.png", (ANCHO_PANTALLA, ALTO_PANTALLA))
        self.fondo_taller    = cargar_imagen("assets/taller.png",     (ANCHO_PANTALLA, ALTO_PANTALLA))
        self.fondo_config    = cargar_imagen("assets/config.png",     (sw(600), sh(300)), alfa=True)
        self.export          = cargar_imagen("assets/export.png", (ANCHO_PANTALLA, ALTO_PANTALLA))

        self.tijeras = cargar_imagen("assets/shears.png", (sw(80), sh(80)),  alfa=True)
        self.semilla = cargar_imagen("assets/semilla.png",(sw(80), sh(75)),  alfa=True)
        self.n0      = cargar_imagen("assets/nivel0.png", (sw(57), sh(63)))
        self.n1      = cargar_imagen("assets/nivel1.png", (sw(60), sh(60)),  alfa=True)
        self.n2      = cargar_imagen("assets/nivel2.png", (sw(100),sh(100)), alfa=True)
        self.n3      = cargar_imagen("assets/nivel3.png", (sw(120),sh(120)), alfa=True)
        self.hoja    = cargar_imagen("assets/hojas.png",  (sw(50), sh(50)),  alfa=True)

        self.g0  = cargar_imagen("assets/givel0.png",   (WW, WH), alfa=True)
        self.g1a = cargar_imagen("assets/givel1a.png",  (WW, WH), alfa=True)
        self.g1b = cargar_imagen("assets/givel1b.png",  (WW, WH), alfa=True)
        self.g2a = cargar_imagen("assets/givel2a.png",  (WW, WH), alfa=True)
        self.g2b = cargar_imagen("assets/givel2b.png",  (WW, WH), alfa=True)
        self.g3a = cargar_imagen("assets/givel3a.png",  (WW, WH), alfa=True)
        self.g3b = cargar_imagen("assets/givel3b.png",  (WW, WH), alfa=True)
        self.g1c = cargar_imagen("assets/lleno.png",    (WW, WH), alfa=True)
        self.cap1= cargar_imagen("assets/capullos1.png",(WW, WH), alfa=True)
        self.cap2= cargar_imagen("assets/capullos2.png",(WW, WH), alfa=True)
        self.cap3= cargar_imagen("assets/capullos3.png",(WW, WH), alfa=True)
        self.muerto = cargar_imagen("assets/muerto.png",(WW, WH), alfa=True)

        self.bar   = cargar_imagen("assets/bar.png",   (sw(630), sh(530)), alfa=True)
        
        self.caja  = cargar_imagen("assets/caja.png",  (CW, CH),           alfa=True)
        self.caja1 = cargar_imagen("assets/caja1.png", (CW, CH),           alfa=True)

        self.sonido_on  = cargar_imagen("assets/sonido on.png",  (btn_w, btn_h), alfa=True)
        self.sonido_off = cargar_imagen("assets/sonido off.png", (btn_w, btn_h), alfa=True)
        self.musica_on  = cargar_imagen("assets/musica on.png",  (btn_w, btn_h), alfa=True)
        self.musica_off = cargar_imagen("assets/musica off.png", (btn_w, btn_h), alfa=True)

        self.tiembar = cargar_imagen("assets/dispositivos/tiembar.png", (sw(260), sh(160)), alfa=True)
        self.upgrade = cargar_imagen("assets/dispositivos/upgrade.png", (sw(130), sh(80)), alfa=True)
        self.horno_off = cargar_imagen("assets/dispositivos/horno off.png", (HW, HH), alfa=True)
        self.horno_on = cargar_imagen("assets/dispositivos/horno on.png", (HW, HH), alfa=True)
        self.c1a = cargar_imagen("assets/dispositivos/caldera1a.png", (CAW, CAH), alfa=True)
        self.c1b = cargar_imagen("assets/dispositivos/caldera1b.png", (CAW, CAH), alfa=True)
        self.c2a = cargar_imagen("assets/dispositivos/caldera2a.png", (CAW, CAH), alfa=True)
        self.c2b = cargar_imagen("assets/dispositivos/caldera2b.png", (CAW, CAH), alfa=True)
        self.c3a = cargar_imagen("assets/dispositivos/caldera3a.png", (CAW, CAH), alfa=True)
        self.c3b = cargar_imagen("assets/dispositivos/caldera3b.png", (CAW, CAH), alfa=True)

        self.ru1 = cargar_imagen("assets/dispositivos/rueca1.png", (RU_W, RU_H), alfa=True)
        self.ru2 = cargar_imagen("assets/dispositivos/rueca2.png", (RU_W, RU_H), alfa=True)
        self.ru3 = cargar_imagen("assets/dispositivos/rueca3.png", (RU_W, RU_H), alfa=True)
        self.ru4 = cargar_imagen("assets/dispositivos/rueca4.png", (RU_W, RU_H), alfa=True)

        self.cesto = cargar_imagen("assets/dispositivos/cesto.png", (CE_W, CE_H), alfa=True)
        self.cesta = cargar_imagen("assets/dispositivos/cesta.png", (CE_W, CE_H), alfa=True)

        self.rueda = []
        for i in range(15):
            ii = i + 1
            self.rueda.append(cargar_imagen(f"assets/dispositivos/anim/{ii}.png", (R_W, R_H), alfa=True))


        self.colorado = cargar_imagen("assets/dispositivos/colorado.png", (COW, COH), alfa=True)
        self.hilo = cargar_imagen("assets/dispositivos/hilo.png", (HIW, HIH), alfa=True)
        self.hiloroja = cargar_imagen("assets/dispositivos/hiloroja.png", (HIW, HIH), alfa=True)
        self.hiloazul = cargar_imagen("assets/dispositivos/hiloazul.png", (HIW, HIH), alfa=True)
        self.hiloama = cargar_imagen("assets/dispositivos/hiloama.png", (HIW, HIH), alfa=True)
        self.hilobla = cargar_imagen("assets/dispositivos/hilobla.png", (HIW, HIH), alfa=True)
        self.bucbla = cargar_imagen("assets/dispositivos/bucbla.png", (CIW, CIH), alfa=True)
        self.bucroja = cargar_imagen("assets/dispositivos/bucroja.png", (CIW, CIH), alfa=True)
        self.bucazul = cargar_imagen("assets/dispositivos/bucazul.png", (CIW, CIH), alfa=True)
        self.bucama = cargar_imagen("assets/dispositivos/bucama.png", (CIW, CIH), alfa=True)

        self.tiempobar = cargar_imagen("assets/tiempobar.png", (TIW, TIH), alfa=True)

        self.este = cargar_imagen("assets/este.png", sp(40, 40), alfa=True)
        self.esteno = cargar_imagen("assets/esteno.png", sp(40, 40), alfa=True)

# ---------------------------------------------------------------------------
# Gestor de sonido
# ---------------------------------------------------------------------------

class GestorSonido:
    def __init__(self):
        self._mixer_available = pygame.mixer.get_init() is not None
        self.current_music = None

        if self._mixer_available:
            try:
                pygame.mixer.music.load("musics/morghesahar.mp3")
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(0.25)
                self.current_music = "morg"
            except Exception:
                self._mixer_available = False

        if self._mixer_available:
            try:
                self._sonidos = {
                    "click":  pygame.mixer.Sound("sounds/click.wav"),
                    "plant":  pygame.mixer.Sound("sounds/plant.wav"),
                    "cut":    pygame.mixer.Sound("sounds/cut.wav"),
                    "mature": pygame.mixer.Sound("sounds/mature.wav"),
                    "error":  pygame.mixer.Sound("sounds/error.wav"),
                    "sell":   pygame.mixer.Sound("sounds/sell.wav"),
                    "horn":   pygame.mixer.Sound("sounds/horn.wav"),
                    "wormer": pygame.mixer.Sound("sounds/wormer.wav"),
                    "hoja":   pygame.mixer.Sound("sounds/hoja.wav"),
                    "liquid": pygame.mixer.Sound("sounds/liquid.wav"),
                    "ignition": pygame.mixer.Sound("sounds/ignition.wav"),
                    "boiling": pygame.mixer.Sound("sounds/boiling.wav"),
                    "burn": pygame.mixer.Sound("sounds/burn.wav"),
                    "boiling": pygame.mixer.Sound("sounds/boiling.wav"),
                    "burn": pygame.mixer.Sound("sounds/burn.wav"),
                    "shling": pygame.mixer.Sound("sounds/shling.wav"),
                    "spinn": pygame.mixer.Sound("sounds/spinn.wav"),
                    "color": pygame.mixer.Sound("sounds/color.wav"),
                    "royal horn": pygame.mixer.Sound("sounds/horn royal.wav"),
                    "port horn": pygame.mixer.Sound("sounds/horn port.wav")
                }
                self._sonidos["spinn"].set_volume(0.2)
            except Exception:
                self._sonidos = {}
                self._mixer_available = False
        else:
            self._sonidos = {}

        self.sonido_activado = True
        self.musica_activada  = True
        self._musica_pausada_actual = False  # tracks last applied pause state

    def reproducir(self, nombre):
        if self._mixer_available and self.sonido_activado:
            sonido = self._sonidos.get(nombre)
            if sonido:
                sonido.play()

    def actualizar_musica(self):
        if not self._mixer_available:
            return
        # Only call pause()/unpause() when the desired state actually changes.
        # Calling these every single frame regardless of state hammers the
        # audio backend continuously and can eventually stall/hang some
        # Windows audio drivers after sustained play.
        quiere_pausada = not self.musica_activada
        if quiere_pausada != self._musica_pausada_actual:
            if quiere_pausada:
                pygame.mixer.music.pause()
            else:
                pygame.mixer.music.unpause()
            self._musica_pausada_actual = quiere_pausada
    
    def cambiar_musica(self, estado):
        if estado.sala == "export":
            if self._mixer_available and self.current_music != "dock":
                pygame.mixer.music.load("musics/dock.mp3")
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(0.25)
                self.current_music = "dock"
        else: 
            if self._mixer_available and self.current_music != "morg":
                pygame.mixer.music.load("musics/morghesahar.mp3")
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(0.25)
                self.current_music = "morg"


# ---------------------------------------------------------------------------
# Estado del juego
# ---------------------------------------------------------------------------

class EstadoJuego:
    def __init__(self):
        self.fps = FPS
        self.lang = "English"
        self.diccionario: dict = {}
        ##############
        self.dinero   = 500
        self.parcelas: list[Parcela]   = []
        self.semillas: list[Parcela]   = []
        self.cajas:    list[Parcela]   = []
        self.hojas:    list[CajaHojas] = []
        self.gusanos:  list[Gusano]    = []
        self.configs = Configs()
        self.caldera = tallerpy.Caldera(sw(tallerpy.CALDERA_X), sh(tallerpy.CALDERA_Y))
        self.rueca = tallerpy.Rueca(sw(tallerpy.RUX), sh(tallerpy.RUY))
        self.colorado = tallerpy.Colorado(sw(tallerpy.COX), sh(tallerpy.COY))
        self.sala = "granja"
        self.config_abierta = False
        self.rect_tijeras   = pygame.Rect(*TIJERAS_INICIO, sw(80), sh(80))
        self.arrastrando_tijeras = False
        self._ru_origen = (0, 0)
        self.semilla_seleccionada: Parcela | None    = None
        self._origen_semilla = (0, 0)
        self.hoja_seleccionada: CajaHojas | None     = None
        self._origen_hoja    = (0, 0)
        self.gusano_seleccionado: Gusano | None      = None
        self.gusano_info = None
        #
        self.sedas_blanc = 0
        self.sedas_roja = 0
        self.sedas_azul = 0
        self.sedas_amar = 0
        #
        self.capullos   = 0
        self.capucajas  = 0
        self.cajas_taller: list = []
        self.caja_taller_seleccionada = None
        self._origen_caja_taller  = (0, 0)
        self._origen_slot_caja_taller = 0
        self.origen_color = (0, 0)
        ##########
        self.precio_sedas = ex.PrecioSedas()
        self.export_rects = ex.ExportRects(self.precio_sedas)
    
    # -----------------------------------------------------------------
    # Actualizar Diccionario
    # -----------------------------------------------------------------
    def actualizar_lang(self):
        if self.lang == "English":
            self.diccionario = Eng
        elif self.lang == "Espanol":
            self.diccionario = Esp
        elif self.lang == "Hanyu":
            self.diccionario = Han
        
    # ------------------------------------------------------------------
    # Inicializar desde guardado
    # -----------c-------------------------------
    def construir_desde_guardado(self, datos: dict):
        self.fps = datos.get("fps", FPS)
        self.lang = datos.get("lang", "English")
        self.sala = datos.get("sala", "granja")
        self.dinero   = datos.get("dinero",    500)
        self.capullos = datos.get("capullos",  0)
        self.capucajas = datos.get("capucajas", 0)
        self.sedas_blanc = datos.get("sedas_blanc", 0)
        self.sedas_roja = datos.get("sedas_roja", 0)
        self.sedas_azul = datos.get("sedas_azul", 0)
        self.sedas_amar = datos.get("sedas_amar", 0)

        er = self.export_rects
        for edatos in datos.get("exp_datos", []):
            ed = er.ExportDelay(er, 0, 0)
            ed.lugar = edatos["lugar"]
            ed.exportado = edatos["exportado"]
            ed.exportado_en = edatos["exportado_en"]
            ed.dueda = edatos["dueda"]
            ed.delay = edatos["delay"]
            er.delayers.append(ed)



        ps = self.precio_sedas
        for pr in datos.get("prec_datos", []):
            ps.apreciado = pr["aprec"]
            ps.blanc_local = pr["bl"]; ps.bl_prev = pr["blp"]
            ps.blanc_royal = pr["br"]; ps.br_prev = pr["brp"]
            ps.blanc_port = pr["bp"]; ps.bp_prev = pr["bpp"]
            ps.roja_local = pr["rl"]; ps.rl_prev = pr["rlp"]
            ps.roja_royal = pr["rr"]; ps.rr_prev = pr["rrp"]
            ps.roja_port = pr["rp"]; ps.rp_prev = pr["rpp"]
            ps.azul_local = pr["al"]; ps.al_prev = pr["alp"]
            ps.azul_royal = pr["ar"]; ps.ar_prev = pr["arp"]
            ps.azul_port = pr["ap"]; ps.ap_prev = pr["app"]
            ps.amar_local = pr["aml"]; ps.aml_prev = pr["amlp"]
            ps.amar_royal = pr["amr"]; ps.amr_prev = pr["amrp"]
            ps.amar_port = pr["amp"]; ps.amp_prev = pr["ampp"]
        ps._get_dict()


        for codatos in datos.get("codatos", []):
            self.colorado.hilocolor = codatos["hilocolor"]
            self.colorado.hilo_count = codatos["hilo_count"]
            self.colorado.roja.count = codatos["roja_count"]
            self.colorado.azul.count = codatos["azul_count"]
            self.colorado.amar.count = codatos["amar_count"]

        for rdatos in datos.get("rueca_data", []):
            self.rueca.on = rdatos["on"]
            self.rueca.lleno = rdatos["lleno"]
            self.rueca.lleno_en = rdatos["lleno_en"]
            self.rueca.count_ces = rdatos["count_ces"]
            self.rueca.count_tra = rdatos["count_tra"]
            self.rueca.estapa = rdatos["estapa"]

        for cdatos in datos.get("caldera_data", []):
            self.caldera.on = cdatos["on"]
            self.caldera.nivel = cdatos["nivel"]
            self.caldera.lleno = cdatos["lleno"]
            self.caldera.lleno_en = cdatos["lleno_en"]
            self.caldera.tiempo = cdatos["tiempo"]
            self.caldera.tiempo_esp = cdatos["tiempesp"]
            self.caldera.upcosta = cdatos["upcosta"]
            self.caldera.sonido_maduro_reproducido = cdatos["sonido_maduro"]
            self.caldera.sonido_maturo_reproducido = cdatos["sonido_maturo"]

        for col in range(COLS_PARCELAS):
            for fila in range(FILAS_PARCELAS):
                self.parcelas.append(
                    Parcela(
                        ORIGEN_X_PARCELA + col * ESPACIO_X_PARCELA,
                        ORIGEN_Y_PARCELA + fila * ESPACIO_Y_PARCELA,
                    )
                )

        for i, pdatos in enumerate(datos.get("plots", [])):
            if i < len(self.parcelas):
                self.parcelas[i].etapa    = pdatos["etapa"]
                self.parcelas[i].sembrada = pdatos["sembrada"]
                self.parcelas[i].sembrada_en = pdatos.get("sembrada_en")
                self.parcelas[i].sonido_maduro_reproducido = pdatos.get("sonido_maduro_reproducido", False)

        for sdatos in datos.get("seeds_data", []):
            x, y = posicion_grilla(sdatos["slot"], ORIGEN_X_SEMILLA, ORIGEN_Y_SEMILLA, ESPACIO_X_SEMILLA, ESPACIO_Y_SEMILLA, 2)
            self.semillas.append(Parcela(x, y))

        for cdatos in datos.get("cajas_data", []):
            x, y = posicion_grilla(cdatos["slot"], ORIGEN_X_CAJA, ORIGEN_Y_CAJA, ESPACIO_X_CAJA, ESPACIO_Y_CAJA, 5)
            self.cajas.append(Parcela(x, y))

        for hdatos in datos.get("hojas_data", []):
            x, y = posicion_grilla(hdatos["slot"], ORIGEN_X_HOJAS, ORIGEN_Y_HOJAS, ESPACIO_X_HOJAS, ESPACIO_Y_HOJAS, HOJAS_POR_COL)
            self.hojas.append(CajaHojas(x, y))

        for ctdatos in datos.get("cajas_taller_data", []):
            count = ctdatos.get("count", 0)
            slot  = ctdatos.get("slot")
            if slot is None:
                slot = len(self.cajas_taller)
            x, y = tallerpy.posicion_caja_taller(slot)
            self.cajas_taller.append(tallerpy.Caja(x, y, count, slot))

        worms_data = datos.get("worms_data", [])
        for gdatos in worms_data:
            pos_index = gdatos.get("pos_index", len(self.gusanos))
            x, y = POSICIONES_GUSANO[pos_index]
            self.gusanos.append(Gusano(x, y))

        for i, gdatos in enumerate(worms_data):
            self.gusanos[i].sembrada_en = gdatos.get("sembrada_en")
            self.gusanos[i].edad        = gdatos.get("edad",   0)
            self.gusanos[i].hambre      = gdatos.get("hambre", 0)
            self.gusanos[i].salud       = gdatos.get("salud",  100)
            self.gusanos[i].vivo        = gdatos.get("vivo",   True)

            g = self.gusanos[i]
            if not g.vivo or g.sembrada_en is None:
                continue

            ahora          = time.time()
            guardado_en    = gdatos.get("guardado_en", ahora)
            tiempo_offline = ahora - guardado_en

            if tiempo_offline <= 0:
                if g.edad == 1: g.tasa = TASA1
                elif g.edad == 2: g.tasa = TASA2
                elif g.edad == 3: g.tasa = TASA3
                continue

            etapas = [
                (0,              GRECER_ESTAPA1, 0),
                (GRECER_ESTAPA1, GRECER_ESTAPA2, TASA1),
                (GRECER_ESTAPA2, GRECER_ESTAPA3, TASA2),
                (GRECER_ESTAPA3, GRECER_MADURO,  TASA3),
                (GRECER_MADURO,  float("inf"),   0),
            ]

            edad_al_guardar = guardado_en - g.sembrada_en
            for inicio_etapa, fin_etapa, tasa_etapa in etapas:
                inicio_seg = max(edad_al_guardar, inicio_etapa)
                fin_seg    = min(edad_al_guardar + tiempo_offline, fin_etapa)
                duracion   = fin_seg - inicio_seg
                if duracion <= 0 or tasa_etapa == 0:
                    continue
                hambre_ganada  = duracion * tasa_etapa
                hambre_anterior = g.hambre
                g.hambre = min(100, g.hambre + hambre_ganada)
                if g.hambre >= 100:
                    if hambre_anterior >= 100:
                        tiempo_danio = duracion
                    else:
                        tiempo_lleno = (100 - (g.hambre - hambre_ganada)) / tasa_etapa
                        tiempo_danio = duracion - tiempo_lleno
                    g.salud = max(0, g.salud - tiempo_danio * LIMITE)
                if g.salud <= 0:
                    g.vivo = False
                    break

            if g.vivo:
                edad_total = ahora - g.sembrada_en
                if edad_total >= GRECER_MADURO:
                    g.edad = 4; g.tasa = 0; g.capullo = True
                    if not g.sonido_maduro_reproducido:
                        g.sonido_maduro_reproducido = True
                elif edad_total >= GRECER_ESTAPA3:
                    g.edad = 3; g.tasa = TASA3
                elif edad_total >= GRECER_ESTAPA2:
                    g.edad = 2; g.tasa = TASA2
                elif edad_total >= GRECER_ESTAPA1:
                    g.edad = 1; g.tasa = TASA1
                else:
                    g.edad = 0; g.tasa = 0

    def _grid_index(self, x, y, origen_x, origen_y, espacio_x, espacio_y, por_col):
        col  = round((x - origen_x) / espacio_x) if espacio_x else 0
        fila = round((y - origen_y) / espacio_y) if espacio_y else 0
        return col * por_col + fila

    def a_dict(self) -> dict:
        ps = self.precio_sedas
        now = time.time()
        return {
            "fps": self.fps,
            "lang": self.lang,
            "sala": self.sala,
            "dinero":    self.dinero,
            "capullos":  self.capullos,
            "capucajas": self.capucajas,
            "sedas_blanc": self.sedas_blanc,
            "sedas_roja": self.sedas_roja,
            "sedas_azul": self.sedas_azul,
            "sedas_amar": self.sedas_amar,
            "sonido": True,
            "musica": True,
            "plots": [p.a_dict() for p in self.parcelas],
            "seeds_data": [
                {"slot": self._grid_index(s.x, s.y, ORIGEN_X_SEMILLA, ORIGEN_Y_SEMILLA, ESPACIO_X_SEMILLA, ESPACIO_Y_SEMILLA, 2)}
                for s in self.semillas
            ],
            "cajas_data": [
                {"slot": self._grid_index(c.x, c.y, ORIGEN_X_CAJA, ORIGEN_Y_CAJA, ESPACIO_X_CAJA, ESPACIO_Y_CAJA, 5)}
                for c in self.cajas
            ],
            "hojas_data": [
                {"slot": self._grid_index(h.x, h.y, ORIGEN_X_HOJAS, ORIGEN_Y_HOJAS, ESPACIO_X_HOJAS, ESPACIO_Y_HOJAS, HOJAS_POR_COL)}
                for h in self.hojas
            ],
            "cajas_taller_data": [
                {"slot": c.slot, "count": c.count}
                for c in self.cajas_taller
            ],
            "worms_data": [
                {
                    "sembrada_en": g.sembrada_en,
                    "guardado_en": now,
                    "edad":   g.edad,
                    "hambre": g.hambre,
                    "salud":  g.salud,
                    "vivo":   g.vivo,
                    "pos_index": POSICIONES_GUSANO.index((g.x, g.y)) if (g.x, g.y) in POSICIONES_GUSANO else 0,
                }
                for g in self.gusanos
            ],
            "caldera_data": [
                {
                    "on": self.caldera.on,
                    "nivel": self.caldera.nivel,
                    "lleno": self.caldera.lleno,
                    "lleno_en": self.caldera.lleno_en,
                    "tiempo": self.caldera.tiempo,
                    "tiempesp": self.caldera.tiempo_esp,
                    "upcosta": self.caldera.upcosta,
                    "sonido_maduro": self.caldera.sonido_maduro_reproducido,
                    "sonido_maturo": self.caldera.sonido_maturo_reproducido
                    }
                ],
            "rueca_data": [
                {
                    "on": self.rueca.on,
                    "estapa": self.rueca.estapa,
                    "lleno": self.rueca.lleno,
                    "count_ces": self.rueca.count_ces,
                    "count_tra": self.rueca.count_tra,
                    "lleno_en": self.rueca.lleno_en
                }
                ],
            "codatos": [
                {
                    "hilocolor": self.colorado.hilocolor,
                    "hilo_count": self.colorado.hilo_count,
                    "roja_count": self.colorado.roja.count,
                    "azul_count": self.colorado.azul.count,
                    "amar_count": self.colorado.amar.count
                }
                ],
            "prec_datos": [
                {   
                    "aprec": ps.apreciado,
                    "bl": ps.blanc_local, "blp": ps.bl_prev, "br": ps.blanc_royal, "brp": ps.br_prev, "bp": ps.blanc_port, "bpp": ps.bp_prev,
                    "rl": ps.roja_local, "rlp": ps.rl_prev, "rr": ps.roja_royal, "rrp": ps.rr_prev, "rp": ps.roja_port, "rpp": ps.rp_prev,
                    "al": ps.azul_local, "alp": ps.al_prev, "ar": ps.azul_royal, "arp": ps.ar_prev, "ap": ps.azul_port, "app": ps.ap_prev,
                    "aml": ps.amar_local, "amlp": ps.aml_prev, "amr": ps.amar_royal, "amrp": ps.amr_prev, "amp": ps.amar_port, "ampp": ps.amp_prev 
                }
                ],
            "exp_datos": [
                {
                    "exportado": exp.exportado,
                    "exportado_en": exp.exportado_en,
                    "dueda": exp.dueda,
                    "lugar": exp.lugar,
                    "delay": exp.delay
                }
                for exp in self.export_rects.delayers
            ]
        }

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------

    def agregar_caja(self):
        ocupadas = {self._grid_index(c.x, c.y, ORIGEN_X_CAJA, ORIGEN_Y_CAJA, ESPACIO_X_CAJA, ESPACIO_Y_CAJA, 5) for c in self.cajas}
        try:
            i = next(j for j in range(MAX_CAJAS) if j not in ocupadas)
            x, y = posicion_grilla(i, ORIGEN_X_CAJA, ORIGEN_Y_CAJA, ESPACIO_X_CAJA, ESPACIO_Y_CAJA, 5)
            self.cajas.append(Parcela(x, y))
        except StopIteration:
            pass  # All slots full, skip

    def agregar_semilla(self):
        ocupadas = {self._grid_index(s.x, s.y, ORIGEN_X_SEMILLA, ORIGEN_Y_SEMILLA, ESPACIO_X_SEMILLA, ESPACIO_Y_SEMILLA, 2) for s in self.semillas}
        try:
            i = next(j for j in range(MAX_SEMILLAS) if j not in ocupadas)
            x, y = posicion_grilla(i, ORIGEN_X_SEMILLA, ORIGEN_Y_SEMILLA, ESPACIO_X_SEMILLA, ESPACIO_Y_SEMILLA, 2)
            self.semillas.append(Parcela(x, y))
        except StopIteration:
            pass  # All slots full, skip

    def agregar_gusano(self):
        ocupadas = {(g.x, g.y) for g in self.gusanos}
        try:
            x, y = next((pos for pos in POSICIONES_GUSANO if pos not in ocupadas))
            g = Gusano(x, y)
            g.sembrada_en = time.time()
            self.gusanos.append(g)
        except StopIteration:
            pass  # All positions full, skip

    def agregar_hoja(self):
        ocupadas = {self._grid_index(h.x, h.y, ORIGEN_X_HOJAS, ORIGEN_Y_HOJAS, ESPACIO_X_HOJAS, ESPACIO_Y_HOJAS, HOJAS_POR_COL) for h in self.hojas}
        try:
            i = next(j for j in range(MAX_HOJAS) if j not in ocupadas)
            x, y = posicion_grilla(i, ORIGEN_X_HOJAS, ORIGEN_Y_HOJAS, ESPACIO_X_HOJAS, ESPACIO_Y_HOJAS, HOJAS_POR_COL)
            self.hojas.append(CajaHojas(x, y))
        except StopIteration:
            pass  # All slots full, skip

    def entregar_hojas(self, sonidos):
        costo = 20 + len(self.cajas)
        caben = (len(self.hojas) + len(self.cajas)) <= MAX_HOJAS
        if not self.cajas:
            sonidos.reproducir("error"); return
        if not caben or self.dinero < costo:
            sonidos.reproducir("error"); return
        self.dinero -= costo
        sonidos.reproducir("horn")
        for _ in range(len(self.cajas)):
            self.agregar_hoja()
        self.cajas.clear()

    def comprar_semilla(self, sonidos):
        if self.dinero >= PRECIO_SEMILLA and len(self.semillas) < MAX_SEMILLAS:
            self.dinero -= PRECIO_SEMILLA
            self.agregar_semilla()
            sonidos.reproducir("sell")
        else:
            sonidos.reproducir("error")

    def vender_hoja(self, sonidos):
        if self.cajas:
            self.dinero += PRECIO_VENTA_HOJA
            self.cajas.pop()
            sonidos.reproducir("sell")
        else:
            sonidos.reproducir("error")

    def comprar_gusano(self, sonidos):
        if self.dinero >= PRECIO_GUSANO and len(self.gusanos) < MAX_GUSANOS:
            self.dinero -= PRECIO_GUSANO
            self.agregar_gusano()
            sonidos.reproducir("sell")
        else:
            sonidos.reproducir("error")

    def vender_capullos(self, sonidos):
        if self.capullos > 0:
            self.dinero += PRECIO_CAPULLO
            self.capullos -= 1
            sonidos.reproducir("sell")
        else:
            sonidos.reproducir("error")

    def entregar_capullos(self, sonidos):
        if self.capullos <= 0:
            sonidos.reproducir("error"); return

        ocupados    = {c.slot for c in self.cajas_taller}
        slots_libres = [i for i in range(tallerpy.TOTAL_SLOTS_TALLER) if i not in ocupados]

        parcial = None
        for c in self.cajas_taller:
            if c.count < 10:
                parcial = c; break

        disponible      = self.capullos
        espacio_parcial = (10 - parcial.count) if parcial else 0
        usar_parcial    = min(disponible, espacio_parcial)
        restante        = disponible - usar_parcial

        num_cajas_llenas = min(restante // 10, len(slots_libres))
        resto            = restante % 10
        num_cajas_nuevas = num_cajas_llenas
        if resto > 0 and num_cajas_nuevas < len(slots_libres):
            num_cajas_nuevas += 1

        if usar_parcial == 0 and num_cajas_nuevas == 0:
            sonidos.reproducir("error"); return

        costo = COSTO_BASE_TALLER + PRECIO_TALLER_POR_CAJA * num_cajas_nuevas
        if self.dinero < costo:
            sonidos.reproducir("error"); return

        self.dinero -= costo
        if usar_parcial > 0:
            parcial.count += usar_parcial

        for i in range(num_cajas_nuevas):
            count = 10 if i < num_cajas_llenas else resto
            slot  = slots_libres[i]
            x, y  = tallerpy.posicion_caja_taller(slot)
            self.cajas_taller.append(tallerpy.Caja(x, y, count, slot))

        usados = usar_parcial + num_cajas_llenas * 10 + (resto if num_cajas_nuevas > num_cajas_llenas else 0)
        self.capullos -= usados
        sonidos.reproducir("horn")

    def eliminar_gusano_muerto(self, gusano):
        if not gusano.vivo and gusano in self.gusanos:
            self.gusanos.remove(gusano)


# ---------------------------------------------------------------------------
# Guardar / cargar
# ---------------------------------------------------------------------------

def guardar_juego(estado: EstadoJuego, sonidos: GestorSonido):
    datos = estado.a_dict()
    datos["sonido"] = sonidos.sonido_activado
    datos["musica"] = sonidos.musica_activada

    archivo_guardado = _ruta_guardado()
    directorio = os.path.dirname(archivo_guardado)
    if directorio:
        os.makedirs(directorio, exist_ok=True)

    with open(archivo_guardado, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4)


def cargar_juego() -> dict:
    archivo_guardado = _ruta_guardado()
    if os.path.exists(archivo_guardado):
        with open(archivo_guardado, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "seeds_data": [{"slot": i} for i in range(14)],
        "plots": [], "cajas_data": [], "hojas_data": [],
        "cajas_taller_data": [], "sala": "granja", "dinero": 500, "fps": FPS, "lang": "English",
        "worms_data": [], "caldera_data": [], "rueca_data": [], "codatos": [], "prec_datos": [], "exp_datos": [],
        "sonido": True, "musica": True,
    }


# ---------------------------------------------------------------------------
# UI rectangles — defined as fractions of screen size via pct_rect()
# All fractions derived from original pixel values / BASE_W or BASE_H
# ---------------------------------------------------------------------------

def _build_ui_rects():
    global rect_puerta_habitacion, rect_puerta_tienda, rect_puerta_taller
    global rect_camion, rect_boton_config
    global rect_toggle_sonido, rect_toggle_musica, rect_atras, rect_quit
    global rect_salida_tienda, rect_semilla_tienda, rect_hoja_tienda, roja_rect, azul_rect, amarect
    global rect_gusano_tienda, rect_vender_capullos, rect_export
    global rect_salida_habitacion, rect_basura_habitacion, rect_taxi_capullos_habitacion
    global rect_salida_taller, rect_salida_export

    # Granja navigation doors / buttons
    rect_puerta_habitacion = pct_rect(825/BASE_W, 355/BASE_H,  77/BASE_W,  70/BASE_H)
    rect_puerta_tienda     = pct_rect(825/BASE_W, 439/BASE_H,  77/BASE_W,  70/BASE_H)
    rect_puerta_taller     = pct_rect(825/BASE_W, 525/BASE_H,  77/BASE_W,  70/BASE_H)
    rect_camion            = pct_rect(820/BASE_W, 165/BASE_H,  85/BASE_W,  60/BASE_H)
    rect_boton_config      = pct_rect(705/BASE_W,  53/BASE_H,  40/BASE_W,  40/BASE_H)

    # Config overlay
    rect_toggle_sonido = pct_rect(275/BASE_W, 190/BASE_H, 100/BASE_W, 30/BASE_H)
    rect_toggle_musica = pct_rect(275/BASE_W, 260/BASE_H, 100/BASE_W, 30/BASE_H)
    rect_atras         = pct_rect(670/BASE_W, 338/BASE_H, 90/BASE_W, 30/BASE_H)
    rect_quit          = pct_rect(577/BASE_W, 338/BASE_H, 88/BASE_W, 30/BASE_H)

    # Tienda
    rect_salida_tienda   = pct_rect(860/BASE_W, 170/BASE_H,  90/BASE_W, 390/BASE_H)
    rect_semilla_tienda  = pct_rect(380/BASE_W, 250/BASE_H, 150/BASE_W, 110/BASE_H)
    rect_hoja_tienda     = pct_rect(185/BASE_W,  50/BASE_H, 165/BASE_W, 135/BASE_H)
    rect_gusano_tienda   = pct_rect( 95/BASE_W, 345/BASE_H, 175/BASE_W,  70/BASE_H)
    rect_vender_capullos = pct_rect(370/BASE_W,  50/BASE_H, 175/BASE_W, 125/BASE_H)
    rect_export          = pct_rect(570/BASE_W, 50/BASE_H, 160/BASE_W, 130/BASE_H)
    roja_rect = pct_rect(640/BASE_W, 265/BASE_H, 45/BASE_W, 65/BASE_H)
    azul_rect = pct_rect(700/BASE_W, 265/BASE_H, 45/BASE_W, 65/BASE_H)
    amarect = pct_rect(755/BASE_W, 265/BASE_H, 45/BASE_W, 65/BASE_H)

    # Habitacion
    rect_salida_habitacion          = pct_rect( 20/BASE_W,  30/BASE_H, 230/BASE_W,  70/BASE_H)
    rect_basura_habitacion          = pct_rect(865/BASE_W, 510/BASE_H,  70/BASE_W, 130/BASE_H)
    rect_taxi_capullos_habitacion   = pct_rect( 18/BASE_W, 570/BASE_H, 112/BASE_W, 120/BASE_H)

    # Taller
    rect_salida_taller = pct_rect(10/BASE_W, 17/BASE_H, 230/BASE_W, 48/BASE_H)

    #Export
    rect_salida_export = pct_rect(885/BASE_W, 20/BASE_H, 40/BASE_W, 47/BASE_H)

# Placeholder globals so the module parses before _build_ui_rects() is called
rect_puerta_habitacion = rect_puerta_tienda = rect_puerta_taller = None
rect_camion = rect_boton_config = None
rect_toggle_sonido = rect_toggle_musica = rect_atras = rect_quit = None
rect_salida_tienda = rect_semilla_tienda = rect_hoja_tienda = None
rect_gusano_tienda = rect_vender_capullos = rect_export = None
rect_salida_habitacion = rect_basura_habitacion = rect_taxi_capullos_habitacion = None
rect_salida_taller = None
roja_rect = azul_rect = amarect = None
rect_salida_export = None


# ---------------------------------------------------------------------------
# Renderizador
# ---------------------------------------------------------------------------

class Renderizador:
    def __init__(self, superficie: pygame.Surface, recursos: GestorRecursos):
        self.superficie = superficie
        self.recursos   = recursos
        # Font sizes scale with vertical resolution
        self.fuente  = pygame.font.Font(None, sh(26))
        self.fuente1 = pygame.font.Font(None, sh(28))
        self.fuente2 = pygame.font.Font(None, sh(36))
        self.fuente3 = pygame.font.Font(None, sh(23))
        self.fuente4 = pygame.font.Font(None, sh(21))
        self.fuente5 = pygame.font.Font(None, sh(30))
        self.nastaliq = pygame.font.SysFont("IranNastaliq", sh(18))
        self.nastaliq2 = pygame.font.SysFont("IranNastaliq", sh(14))
        self.nastaliqgrande = pygame.font.SysFont("IranNastaliq", sh(30))
        self.fuentepeq = pygame.font.Font(None, sh(18))

    def _texto(self, texto, color=(200, 200, 0)):
        return self.fuente.render(texto, True, color)
    def _texto1(self, texto, color=(0, 0, 0)):
        return self.fuente1.render(texto, True, color)
    def _texto2(self, texto, color=(0, 0, 0)):
        return self.fuente3.render(texto, True, color)
    def _nastext(self, texto, color=(0, 0, 0)):
        return self.nastaliq2.render(texto, True, color)
    def _nastext2(self, texto, color=(0, 0, 0)):
        return self.fuentepeq.render(texto, True, color)

    def dibujar_granja(self, estado: EstadoJuego):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.fondo, (0, 0))
        s.blit(self._texto(dic["MAP"]),   sp(845, 240))
        s.blit(self._texto(dic["FARM"]),  sp(843, 327))
        s.blit(self._texto(dic["WORMS"]), sp(830, 410))
        s.blit(self._texto(dic["SHOP"]),  sp(842, 490))
        s.blit(self._texto(dic["MILL"]),  sp(845, 575))

        s.blit(r.tiempobar, (TIX, TIY))
        calendar = time.ctime(time.time())
        s.blit(self.fuente1.render(calendar, True, (200, 200, 0)), (XTI, YTI))

        s.blit(self._texto(f"{round(estado.dinero)}$"),       sp(250, 65))
        s.blit(self._texto(f"{len(estado.semillas)}"), sp(590, 65))
        s.blit(self._texto(f"{len(estado.cajas)} {dic['box']}"),sp(420, 65))

        for parcela in estado.parcelas:
            parcela.dibujar(s, r)
        for caja in estado.cajas:
            caja.dibujar_como_caja(s, r)
        for semilla in estado.semillas:
            semilla.dibujar_como_semilla(s, r)

        s.blit(r.tijeras, (estado.rect_tijeras.x, estado.rect_tijeras.y))

    def dibujar_tienda(self, estado: EstadoJuego):
        s = self.superficie
        dic = estado.diccionario
        s.blit(self.recursos.fondo_tienda, (0, 0))
        s.blit(self._texto1(f"{dic['Sell']}({PRECIO_VENTA_HOJA}$)"),  sp(230,  70))
        s.blit(self.fuente2.render(dic["Leaves"],    True, (30, 100, 30)),      sp(225,  95))
        s.blit(self._texto1(f"{dic['Sell']}({PRECIO_CAPULLO}$)"),     sp(420,  70))
        s.blit(self.fuente2.render(dic["Cocoons"],   True, (250, 250, 250)),    sp(400,  95))
        s.blit(self._texto1(dic["Export"]),                        sp(620,  70))
        s.blit(self.fuente2.render(dic["Silk Reels"],True, (50, 0, 100)),       sp(590,  95))
        s.blit(self._texto2(f"{dic['Seeds']}({PRECIO_SEMILLA}$)"),    sp(425, 330))
        s.blit(self.fuente.render(dic["Its The"],    True, (0, 0, 0)),          sp(150, 270))
        s.blit(self.fuente1.render(dic["Silk"],      True, (50, 0, 100)),       sp(120, 290))
        s.blit(self.fuente.render(f"{dic['Season']}({PRECIO_GUSANO}$)", True, (0,0,0)), sp(155, 290))
        s.blit(self.fuente.render(dic["Paint"], True, (100, 0, 0)), sp(670, 360))
        s.blit(self.fuente.render(dic["By"], True, (0, 100, 0)), sp(725, 360))
        s.blit(self.fuente.render(dic["La Colora"], True, (0, 0, 150)), sp(670, 380))
        s.blit(self.fuente.render(f"({COLOR_PRECIO}$)", True, (0, 0, 0)), sp(750, 380))

        s.blit(self._texto1(dic["Seeds"]),      sp(180, 640))
        s.blit(self._texto1(dic["Leaves"]),     sp(360, 640))
        s.blit(self._texto1(dic["Cocoons"]),    sp(530, 640))
        s.blit(self._texto1(dic["Silk Reels"]), sp(710, 640))

        s.blit(self._texto(f"{round(estado.dinero)}$"),           sp(840,  40))
        s.blit(self._texto(f"{len(estado.semillas)}"),     sp(200, 675))
        s.blit(self._texto(f"{len(estado.cajas)} {dic['box']}"),    sp(357, 675))
        s.blit(self._texto(f"{estado.capullos} {dic['Kg']}"),       sp(540, 675))
        reels = estado.sedas_blanc + estado.sedas_roja + estado.sedas_azul + estado.sedas_amar
        s.blit(self._texto(f"{reels} {dic['reels']}"), sp(725, 675))

        x, y = 552, 250
        s.blit(self._nastext2(dic["Exports :"]), sp(x, y))
        for i, exp in enumerate(estado.export_rects.delayers):
            if exp.exportado:
                c = y + (i + 1) * 30
                exp_text = ex.get_exp_tiempo(exp.exportado_en, exp.delay)
                s.blit(self._nastext2(f"{exp_text} {exp.lugar}"), sp(x, c))
                s.blit(self._nastext2(f"({round(exp.dueda)}$)"), sp(x, c + 13))
                               

    def dibujar_taller(self, estado: EstadoJuego, sonidos: GestorSonido):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.fondo_taller, (0, 0))
        s.blit(self._texto(dic["Back To The Farm"]),            sp( 70, 35))
        s.blit(self._texto(f"{round(estado.dinero)}$"),           sp(680, 34))
        s.blit(self._texto(f"{len(estado.cajas_taller)} {dic['box']}"), sp(780, 34))
        s.blit(self._texto(f"{estado.colorado.hilo_count} {dic['reel']}"), sp(870, 34))

        s.blit(self._texto(f"{estado.sedas_blanc}"), sp(300, 35))
        s.blit(self._texto(f"{estado.sedas_roja}"), sp(395, 35))
        s.blit(self._texto(f"{estado.sedas_azul}"), sp(485, 35))
        s.blit(self._texto(f"{estado.sedas_amar}"), sp(575, 35))

        estado.caldera.dibujar(s, r, self, estado.diccionario)
        estado.rueca.dibujar(s, r, sonidos, self, estado.diccionario)
        estado.colorado.dibujar(s, r, self.fuente)
        
        for caja in estado.cajas_taller:
            if not caja.arrastrando:
                caja.dibujar(s, r)
        if estado.caja_taller_seleccionada and estado.caja_taller_seleccionada.arrastrando:
            estado.caja_taller_seleccionada.dibujar(s, r)

    def dibujar_habitacion(self, estado: EstadoJuego):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.fondo_habitacion, (0, 0))
        s.blit(self._texto(dic["Back To The Farm"]),             sp( 85,  60))
        s.blit(self._texto(f"{round(estado.dinero)}$"),            sp(440,  62))
        s.blit(self._texto(f"{len(estado.hojas)} {dic['leaves']}"),  sp(570,  60))
        s.blit(self._texto(f"{len(estado.gusanos)} {dic['boxes']}"), sp(700,  60))
        s.blit(self._texto(f"{estado.capullos} {dic['Kg']}"),        sp(840,  60))

        for h in estado.hojas:
            if not h.arrastrando:
                h.dibujar(s, r)
        for g in estado.gusanos:
            if not g.arrastrando:
                g.dibujar(s, r)
        if estado.hoja_seleccionada and estado.hoja_seleccionada.arrastrando:
            estado.hoja_seleccionada.dibujar(s, r)
        if estado.gusano_seleccionado and estado.gusano_seleccionado.arrastrando:
            estado.gusano_seleccionado.dibujar(s, r)

        if estado.gusano_info is not None:
            g = estado.gusano_info
            s.blit(r.bar, sp(170, 390))
            s.blit(self._texto(dic["Age"]),    sp(290, 605))
            s.blit(self._texto(dic["Health"]), sp(460, 605))
            s.blit(self._texto(dic["Hunger"]), sp(625, 605))

            nombres_edad = {0: dic["Newborn"], 1: dic["Small"], 2: dic["Young"], 3: dic["Old"], 4: dic["Cocoon"]}
            texto_edad = nombres_edad.get(g.edad, "?")
            if g.vivo:
                texto_salud = dic["Healthy"] if g.salud >= 80 else (dic["Fine"] if g.salud >= 20 else dic["Damaged"])
            else:
                texto_salud = dic["Dead"]
            texto_hambre = dic["Full"] if g.hambre <= 20 else (dic["Hungry"] if g.hambre <= 80 else dic["Starving"])

            s.blit(self._texto(texto_edad),   sp(300, 630))
            s.blit(self._texto(texto_salud),  sp(470, 630))
            s.blit(self._texto(texto_hambre), sp(630, 630))

    def dibujar_config(self, sonidos: GestorSonido, estado: EstadoJuego):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        d,  dd = sw(15), sh(43)
        s.blit(r.fondo_config, sp(200, 100))
        s.blit(self._texto(dic["Back"], color=(0, 0, 0)), sp(695, 345))
        s.blit(self.fuente4.render(dic["Save & Quit"], True, (0, 0, 0)), sp(580, 345))
        s.blit(r.sonido_on if sonidos.sonido_activado else r.sonido_off,
               (rect_toggle_sonido.x - d, rect_toggle_sonido.y - dd))
        s.blit(r.musica_on if sonidos.musica_activada else r.musica_off,
               (rect_toggle_musica.x - d, rect_toggle_musica.y - dd))

        s.blit(self._texto(dic["FPS: "], color=(0, 0, 0)), sp(470, 155))
        for con in estado.configs.fpslist:
            con.dibujar(s, r, self._texto)

        s.blit(self._texto(dic["Language: "], color=(0, 0, 0)), sp(470, 200))
        for con in estado.configs.langlist:
            con.dibujar(s, r, self._texto)
        
        s.blit(self._texto(dic["Account: "], color=(0, 0, 0)), sp(470, 295))
        s.blit(self._texto(f"{ARCH}", color=(0, 0, 0)), sp(550, 295))

    def dibujar_export(self, estado: EstadoJuego):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.export, (0, 0))
        s.blit(self.nastaliq.render(dic["Export By"], True, (0, 0, 0)), sp(37, 225))
        s.blit(self.nastaliq.render(dic["Click The Coins"], True, (0, 0, 0)), sp(24, 255))
        s.blit(self.nastaliq.render(dic["Local  Merchant"], True, (200, 200, 0)), sp(230, 215))
        s.blit(self.nastaliq.render(dic["Royal  Company"], True, (200, 0, 0)), sp(475, 215))
        s.blit(self.nastaliq.render(dic["Puerto  De  Barcelona"], True, (0, 0, 200)), sp(700, 215))

        s.blit(self._texto(f"{round(estado.dinero)}$"), sp(205, 36))
        s.blit(self._texto(f"{estado.sedas_blanc}"), sp(355, 36))
        s.blit(self._texto(f"{estado.sedas_roja}"), sp(500, 36))
        s.blit(self._texto(f"{estado.sedas_azul}"), sp(640, 36))
        s.blit(self._texto(f"{estado.sedas_amar}"), sp(785, 36))

        s.blit(self._nastext(f"{dic['Maximum']}  {ex.LOCAL_MAX}  {dic['Reels']}"), sp(230, 255))
        s.blit(self._nastext(dic["Immediate  Payment"]), sp(220, 275))
        s.blit(self._nastext(f"{dic['Min']} :  {ex.ROYAL_MIN},     {dic['Max']} :  {ex.ROYAL_MAX}    {dic['Reels']}"), sp(455, 255))
        s.blit(self._nastext(f"{round(ex.ROYAL_DELAY / 3600)}   {dic['Hours To Pay']}  (''{dic['Single']}'')"), sp(450, 275))
        s.blit(self._nastext(f"{dic['Deliver Cost']}  {ex.DELIV_COST}  +  {ex.DELIV_PER} {dic['Per Reel']}"), sp(670, 255))
        s.blit(self._nastext(f"{round(ex.PORT_DELAY / 3600)}   {dic['Hours To Pay']}"), sp(720, 275))

        estado.precio_sedas.dibujar(s, r, self.nastaliqgrande, self.nastaliq)

        

# ---------------------------------------------------------------------------
# Manejador de entrada
# ---------------------------------------------------------------------------

class ManejadorEntrada:

    def manejar_click(self, pos, estado: EstadoJuego, sonidos: GestorSonido):
        if estado.sala == "taller":
            self._click_taller(pos, estado, sonidos)
        elif estado.sala == "habitacion":
            self._click_habitacion(pos, estado, sonidos)
        elif estado.sala == "tienda":
            self._click_tienda(pos, estado, sonidos)
        elif estado.sala == "export":
            self._click_export(pos, estado, sonidos)
        elif estado.config_abierta:
            self._click_config(pos, estado, sonidos)
        else:
            self._click_granja(pos, estado, sonidos)


    def _click_taller(self, pos, estado, sonidos): 
        if rect_salida_taller.collidepoint(pos):
            estado.sala = "granja"; sonidos.reproducir("click"); return
        ruc = estado.rueca
        if ruc.rueca.collidepoint(pos):
            if ruc.estapa == 4 and estado.colorado.hilo_count == 0:
                estado.colorado.hilo_count = round(ruc.count_tra / 10); ruc.count_tra = 0
                ruc.lleno_en = None; ruc.estapa = 1; ruc.on = False; sonidos.reproducir("shling"); return
            else: sonidos.reproducir("error"); return

        if ruc.cesta.collidepoint(pos):
            estado._ru_origen = (ruc.cesta.x, ruc.cesta.y)
            ruc.arrastrando = True
        for caja in estado.cajas_taller:
            if caja.rect.collidepoint(pos):
                estado.caja_taller_seleccionada = caja
                caja.arrastrando = True
                estado._origen_caja_taller      = (caja.rect.x, caja.rect.y)
                estado._origen_slot_caja_taller = caja.slot
                break
        cal = estado.caldera
        if cal.horno.collidepoint(pos):
            cal.on = not cal.on; sonidos.reproducir("ignition")
            if not cal.lleno: return
            if cal.on:
                cal.lleno_en = time.time()
            else:
                if cal.lleno_en is None: return
                pasa = time.time() - cal.lleno_en
                cal.lleno_en = None        
                if pasa > cal.tiempo and pasa < cal.tiempo + cal.tiempo_esp:
                    estado.rueca.count_ces += estado.capucajas
                    estado.rueca.lleno = True
                    estado.capucajas = 0
                    cal.lleno = False
                    cal.sonido_maduro_reproducido = False
                    cal.sonido_maturo_reproducido = False
                    return
        if cal.upgrade.collidepoint(pos):
            if cal.nivel < 3 and estado.dinero >= cal.upcosta:
                estado.dinero -= cal.upcosta; cal.nivel += 1; sonidos.reproducir("sell")
            else: sonidos.reproducir("error")  
            if cal.nivel == 2:
                cal.tiempo = CALDERA_TIEMPO2
                cal.tiempo_esp = CALDERA_ESP2
                cal.upcosta = UPCOSTA2
            elif cal.nivel == 3:
                cal.tiempo = CALDERA_TIEMPO3; cal.tiempo_esp = CALDERA_ESP3
        col = estado.colorado
        for colo in col.colist:
            if colo.rect.collidepoint(pos): colo.arrast = True; estado.origen_color = colo.rect.x, colo.rect.y; return
        if col.hilo.collidepoint(pos):
            if col.hilo_count > 0 and col.hilocolor is not None:
                if col.hilocolor == "blanc": estado.sedas_blanc += col.hilo_count; 
                elif col.hilocolor == "roja": estado.sedas_roja += col.hilo_count; 
                elif col.hilocolor == "azul": estado.sedas_azul += col.hilo_count;
                else: estado.sedas_amar += col.hilo_count
                col.hilo_count = 0; col.hilocolor = None; sonidos.reproducir("shling"); return

    def _click_habitacion(self, pos, estado, sonidos):
        if rect_salida_habitacion.collidepoint(pos):
            estado.sala = "granja"; estado.gusano_info = None
            sonidos.reproducir("click"); return
        if rect_taxi_capullos_habitacion.collidepoint(pos):
            estado.entregar_capullos(sonidos); return
        for gusano in estado.gusanos:
            if gusano.edad == 4 and gusano.vivo and gusano.rect.collidepoint(pos):
                if gusano.salud >= 80:   estado.capullos += 20
                elif gusano.salud > 20:  estado.capullos += 9
                else:                    estado.capullos += 4
                gusano.vivo = False; gusano.capullo = False
                if estado.gusano_info is gusano: estado.gusano_info = None
                sonidos.reproducir("wormer"); return
        clicked_worm = None
        for gusano in estado.gusanos:
            if gusano.rect.collidepoint(pos):
                clicked_worm = gusano; break
        if clicked_worm is not None:
            estado.gusano_info = None if estado.gusano_info is clicked_worm else clicked_worm
        else:
            estado.gusano_info = None
        for gusano in estado.gusanos:
            if gusano.rect.collidepoint(pos) and not gusano.arrastrando:
                estado.gusano_seleccionado = gusano; gusano.arrastrando = True; break
        if not estado.gusano_seleccionado:
            for hoja in estado.hojas:
                if hoja.rect.collidepoint(pos):
                    estado.hoja_seleccionada = hoja; hoja.arrastrando = True
                    estado._origen_hoja = (hoja.rect.x, hoja.rect.y); break

    def _click_tienda(self, pos, estado, sonidos):
        if rect_salida_tienda.collidepoint(pos):
            estado.sala = "granja"; sonidos.reproducir("click")
        elif rect_hoja_tienda.collidepoint(pos):
            estado.vender_hoja(sonidos)
        elif rect_semilla_tienda.collidepoint(pos):
            estado.comprar_semilla(sonidos)
        elif rect_gusano_tienda.collidepoint(pos):
            estado.comprar_gusano(sonidos)
        elif rect_vender_capullos.collidepoint(pos):
            estado.vender_capullos(sonidos)
        elif rect_export.collidepoint(pos):
            estado.sala = "export"; sonidos.reproducir("click"); return
        elif estado.dinero >= COLOR_PRECIO:
            col = estado.colorado
            if roja_rect.collidepoint(pos): estado.dinero -= COLOR_PRECIO; col.roja.count += 1; sonidos.reproducir("sell"); return
            elif azul_rect.collidepoint(pos): estado.dinero -= COLOR_PRECIO; col.azul.count += 1; sonidos.reproducir("sell"); return
            elif amarect.collidepoint(pos): estado.dinero -= COLOR_PRECIO; col.amar.count += 1; sonidos.reproducir("sell"); return

    def _click_export(self, pos, estado, sonidos):
        if rect_salida_export.collidepoint(pos): estado.sala = "tienda"; sonidos.reproducir("click"); return
        estado.export_rects.Exportar(estado, pos, sonidos)
    
    def _click_config(self, pos, estado, sonidos):
        global corriendo
        if rect_quit.collidepoint(pos):
            sonidos.reproducir("click"); guardar_juego(estado, sonidos); corriendo = False

        if rect_toggle_sonido.collidepoint(pos):
            sonidos.sonido_activado = not sonidos.sonido_activado; sonidos.reproducir("click")
        elif rect_toggle_musica.collidepoint(pos):
            sonidos.reproducir("click"); sonidos.musica_activada = not sonidos.musica_activada
        elif rect_atras.collidepoint(pos):
            estado.config_abierta = False; sonidos.reproducir("click")

        for con in estado.configs.fpslist:
            if con.rect.collidepoint(pos):
                estado.fps = con.value; sonidos.reproducir("click"); return
        for con in estado.configs.langlist:
            if con.rect.collidepoint(pos):
                estado.lang = con.value; sonidos.reproducir("click"); return

    def _click_granja(self, pos, estado, sonidos):
        if rect_puerta_habitacion.collidepoint(pos):
            estado.sala = "habitacion"; sonidos.reproducir("click")
        elif rect_puerta_tienda.collidepoint(pos):
            estado.sala = "tienda";     sonidos.reproducir("click")
        elif rect_puerta_taller.collidepoint(pos):
            estado.sala = "taller";     sonidos.reproducir("click")
        elif rect_camion.collidepoint(pos):
            estado.entregar_hojas(sonidos)
        elif rect_boton_config.collidepoint(pos):
            estado.config_abierta = True; sonidos.reproducir("click")
        else:
            for semilla in estado.semillas:
                if semilla.rect.collidepoint(pos):
                    estado.semilla_seleccionada = semilla
                    semilla.arrastrando = True
                    estado._origen_semilla = (semilla.rect.x, semilla.rect.y)
                    break
            if estado.rect_tijeras.collidepoint(pos):
                estado.arrastrando_tijeras = True

    def manejar_movimiento(self, pos, estado: EstadoJuego, sonidos: GestorSonido):
        if estado.sala == "taller":
            if estado.caja_taller_seleccionada and estado.caja_taller_seleccionada.arrastrando:
                estado.caja_taller_seleccionada.rect.center = pos; return
            elif estado.rueca.arrastrando: estado.rueca.cesta.center = pos; return
            for colo in estado.colorado.colist:
                if colo.arrast: colo.rect.center = pos; return


        if estado.sala == "habitacion":
            if estado.gusano_seleccionado and estado.gusano_seleccionado.arrastrando:
                estado.gusano_seleccionado.rect.center = pos
            elif estado.hoja_seleccionada and estado.hoja_seleccionada.arrastrando:
                estado.hoja_seleccionada.rect.center = pos
            return
        if estado.sala != "granja" or estado.config_abierta:
            return
        if estado.semilla_seleccionada and estado.semilla_seleccionada.arrastrando:
            estado.semilla_seleccionada.rect.center = pos
        if estado.arrastrando_tijeras:
            estado.rect_tijeras.center = pos
            self._intentar_corte(estado, sonidos)

    def _intentar_corte(self, estado, sonidos):
        corte_reproducido = False
        for parcela in estado.parcelas:
            if parcela.etapa == 3 and parcela.sembrada:
                if parcela.campo.colliderect(estado.rect_tijeras):
                    if len(estado.cajas) < MAX_CAJAS:
                        parcela.sembrada = False; parcela.sembrada_en = None
                        parcela.sonido_maduro_reproducido = False; parcela.etapa = 0
                        estado.agregar_caja()
                        if not corte_reproducido:
                            sonidos.reproducir("cut"); corte_reproducido = True

    def manejar_soltar(self, estado: EstadoJuego, sonidos: GestorSonido):
        if estado.sala == "taller":
            for colo in estado.colorado.colist:
                if colo.arrast:
                    if estado.colorado.hilo_count > 0:
                        if colo.rect.colliderect(estado.colorado.hilo) and colo.count > 0 and colo.color != "blanc" and colo.color != estado.colorado.hilocolor:
                            estado.colorado.hilocolor = colo.color; colo.count -= 1; sonidos.reproducir("color"); 
                        elif  colo.rect.colliderect(estado.colorado.hilo) and colo.color == "blanc":
                            estado.colorado.hilocolor = colo.color; colo.count -= 1; sonidos.reproducir("color"); 
                    colo.rect.x, colo.rect.y = estado.origen_color; colo.arrast = False; return

            if estado.rueca.arrastrando:
                ruc = estado.rueca
                if not ruc.on and ruc.lleno and ruc.cesta.colliderect(ruc.rueca):
                    ruc.on = True
                    ruc.lleno = False
                    ruc.lleno_en = time.time(); ruc.count_tra = ruc.count_ces; ruc.count_ces = 0
                ruc.cesta.x, ruc.cesta.y = estado._ru_origen
                ruc.arrastrando = False
                
            dragged = estado.caja_taller_seleccionada
            if dragged:
                cal = estado.caldera
                for caja in list(estado.cajas_taller):
                    if not cal.lleno and caja.rect.colliderect(cal.caldera):
                        cal.lleno = True
                        if cal.on: cal.lleno_en = time.time()
                        estado.capucajas = caja.count
                        estado.cajas_taller.remove(caja)
                        sonidos.reproducir("liquid")
                        break

                otro   = None
                centro = dragged.rect.center
                for c in estado.cajas_taller:
                    if c is not dragged and c.rect.collidepoint(centro):
                        otro = c; break
                if otro is not None:
                    dragged.slot, otro.slot = otro.slot, dragged.slot
                    ox,  oy  = tallerpy.posicion_caja_taller(dragged.slot)
                    dragged.rect.x, dragged.rect.y = ox,  oy
                    dragged.x,      dragged.y      = ox,  oy
                    ox2, oy2 = tallerpy.posicion_caja_taller(otro.slot)
                    otro.rect.x,  otro.rect.y  = ox2, oy2
                    otro.x,       otro.y       = ox2, oy2
                else:
                    dragged.rect.x, dragged.rect.y = estado._origen_caja_taller
                    dragged.x,      dragged.y      = estado._origen_caja_taller
                dragged.arrastrando = False
                estado.caja_taller_seleccionada = None
            return

        if estado.sala == "habitacion":
            if estado.gusano_seleccionado:
                if rect_basura_habitacion.colliderect(estado.gusano_seleccionado.rect):
                    if estado.gusano_seleccionado in estado.gusanos:
                        estado.gusanos.remove(estado.gusano_seleccionado)
                    sonidos.reproducir("cut")
                else:
                    dragged = estado.gusano_seleccionado
                    swapped = False
                    for otro in estado.gusanos:
                        if otro is not dragged and otro.rect.colliderect(dragged.rect):
                            dragged.x, otro.x = otro.x, dragged.x
                            dragged.y, otro.y = otro.y, dragged.y
                            dragged.rect.x, dragged.rect.y = dragged.x, dragged.y
                            otro.rect.x,    otro.rect.y    = otro.x,    otro.y
                            dragged.parcela.x, dragged.parcela.y = dragged.x, dragged.y
                            otro.parcela.x,    otro.parcela.y    = otro.x,    otro.y
                            swapped = True; break
                    if not swapped:
                        dragged.rect.x = dragged.x; dragged.rect.y = dragged.y
                estado.gusano_seleccionado.arrastrando = False
                estado.gusano_seleccionado = None
                return
            if estado.hoja_seleccionada:
                alimentado = False
                for gusano in list(estado.gusanos):
                    if (gusano.rect.colliderect(estado.hoja_seleccionada.rect)
                            and gusano.vivo and gusano.edad not in (0, 4)):
                        gusano.alimentar()
                        if estado.hoja_seleccionada in estado.hojas:
                            estado.hojas.remove(estado.hoja_seleccionada)
                        sonidos.reproducir("hoja")
                        alimentado = True; break
                if not alimentado:
                    estado.hoja_seleccionada.rect.x, estado.hoja_seleccionada.rect.y = estado._origen_hoja
                estado.hoja_seleccionada.arrastrando = False
                estado.hoja_seleccionada = None
            return

        if estado.sala != "granja" or estado.config_abierta:
            return

        if estado.semilla_seleccionada:
            colocada = False
            for parcela in estado.parcelas:
                if parcela.campo.colliderect(estado.semilla_seleccionada.rect) and not parcela.sembrada:
                    parcela.sembrada    = True
                    parcela.sembrada_en = time.time()
                    sonidos.reproducir("plant")
                    if estado.semilla_seleccionada in estado.semillas:
                        estado.semillas.remove(estado.semilla_seleccionada)
                    colocada = True; break
            if not colocada:
                estado.semilla_seleccionada.rect.x, estado.semilla_seleccionada.rect.y = estado._origen_semilla
            estado.semilla_seleccionada.arrastrando = False
            estado.semilla_seleccionada = None

        estado.arrastrando_tijeras = False
        estado.rect_tijeras.x, estado.rect_tijeras.y = TIJERAS_INICIO


# ---------------------------------------------------------------------------
# Principal
# ---------------------------------------------------------------------------

def principal():
    global corriendo
    pygame.init()
    pygame.font.init()
    try:
        pygame.mixer.init()
    except Exception:
        pass

    pantalla = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
    pygame.display.set_caption("La Granja De Seda")

    # Initialise scale-dependent constants now that we know the display size
    estado = EstadoJuego()
    tallerpy.init_scale(ANCHO_PANTALLA, ALTO_PANTALLA)
    ex.init_scale(ANCHO_PANTALLA, ALTO_PANTALLA)
    _rebuild_scaled_constants()
    _build_ui_rects()

    reloj = pygame.time.Clock()

    recursos = GestorRecursos()
    sonidos  = GestorSonido()

    datos_guardados = cargar_juego()
    sonidos.sonido_activado = datos_guardados.get("sonido", True)
    sonidos.musica_activada  = datos_guardados.get("musica", True)

    estado.construir_desde_guardado(datos_guardados)

    renderizador = Renderizador(pantalla, recursos)
    manejador    = ManejadorEntrada()

    corriendo = True
    while corriendo:
        try:
            _heartbeat("loop_start")
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    guardar_juego(estado, sonidos)
                    corriendo = False
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    _heartbeat("manejar_click")
                    manejador.manejar_click(evento.pos, estado, sonidos)
                elif evento.type == pygame.MOUSEMOTION:
                    _heartbeat("manejar_movimiento")
                    manejador.manejar_movimiento(evento.pos, estado, sonidos)
                elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                    _heartbeat("manejar_soltar")
                    manejador.manejar_soltar(estado, sonidos)

            delta = reloj.get_time() / 1000.0
            
            #Actualizar
            _heartbeat("actualizar_lang")
            try:
                estado.actualizar_lang()
            except Exception as e:
                logging.error(f"ERROR in actualizar_lang: {e}", exc_info=True)

            _heartbeat("config_actualizar")
            try:
                for con in estado.configs.fpslist:
                    con.actualizar(estado)
                for con in estado.configs.langlist:
                    con.actualizar(estado)
            except Exception as e:
                logging.error(f"ERROR in config actualizar: {e}", exc_info=True)

            _heartbeat("export_precio")
            try:
                estado.precio_sedas.Apreciar(ex.PRECIO_TIEMPO)
                estado.export_rects.actualizar(estado, sonidos)
            except Exception as e:
                logging.error(f"ERROR in export/precio: {e}", exc_info=True)

            _heartbeat("taller")
            try:
                estado.caldera.actualizar(sonidos)
                estado.rueca.actualizar(estado)
            except Exception as e:
                logging.error(f"ERROR in taller: {e}", exc_info=True)

            _heartbeat("parcelas")
            try:
                for parcela in estado.parcelas:
                    parcela.actualizar(sonidos)
            except Exception as e:
                logging.error(f"ERROR in parcelas: {e}", exc_info=True)

            _heartbeat("gusanos")
            try:
                for gusano in estado.gusanos:
                    gusano.actualizar(delta, sonidos)
            except Exception as e:
                logging.error(f"ERROR in gusanos: {e}", exc_info=True)
            
            _heartbeat("musica")
            sonidos.cambiar_musica(estado)
            sonidos.actualizar_musica()

            _heartbeat("dibujar_room")
            try:
                if estado.sala == "tienda":
                    renderizador.dibujar_tienda(estado)
                elif estado.sala == "export":
                    renderizador.dibujar_export(estado)
                elif estado.sala == "habitacion":
                    renderizador.dibujar_habitacion(estado)
                elif estado.sala == "taller":
                    renderizador.dibujar_taller(estado, sonidos)
                else:
                    renderizador.dibujar_granja(estado)
            except Exception as e:
                logging.error(f"ERROR in drawing room: {e}", exc_info=True)

            _heartbeat("dibujar_config")
            try:
                if estado.config_abierta:
                    renderizador.dibujar_config(sonidos, estado)
            except Exception as e:
                logging.error(f"ERROR in drawing config: {e}", exc_info=True)

            _heartbeat("tick_update")
            reloj.tick(estado.fps)
            pygame.display.update()
        except Exception as e:
            logging.error(f"ERROR: {type(e).__name__}: {e}", exc_info=True)
            # Try to continue rather than crashing
            try:
                reloj.tick(estado.fps)
                pygame.display.update()
            except:
                pass

    # ------------------------------------------------------------------
    # Clean up before handing control back to the caller. main.py may be
    # launched in-process by launcher.py, which keeps its own pygame
    # loop running afterwards — if we don't stop the music here, it
    # just keeps playing forever since nothing else will ever stop it.
    # ------------------------------------------------------------------
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()


if __name__ == "__main__":
    principal()
