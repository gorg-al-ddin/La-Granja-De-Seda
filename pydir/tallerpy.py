import pygame
import time
import math

# ---------------------------------------------------------------------------
# Base design resolution (original authoring resolution)
# ---------------------------------------------------------------------------
BASE_W, BASE_H = 950, 730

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

RUECA_TIEMPO = 600
RUCESTAPA1 = 0
RUCESTAPA2 = 300

#---------------------------------------------------------------------------
#GET_TIME
#---------------------------------------------------------------------------
def get_caltime(lleno_en, tiempo, esp, dic):
    if lleno_en is None: return dic['Is Not Cooking']
    nes = (lleno_en + tiempo) - time.time()
    if nes >= 0: 
        mins = int(nes // 60)
        secs = int(nes % 60)
        return f"{mins:02}:{secs:02} {dic['Until Cook']}"
    else: 
        nes = (lleno_en + tiempo + esp) - time.time()
        mins = int(nes // 60)
        secs = int(nes % 60)
        return f"{mins:02}:{secs:02} {dic['Until Burn!']}"

def get_ructime(lleno_en, tiempo, count, dic):
    if lleno_en is None: return dic['Is Not Spinning']
    nes = (lleno_en + tiempo) - time.time()
    
    if nes >= 0:
        if nes <= 3600:
            mins = int(nes // 60)
            secs = int(nes % 60)
            return f"{mins:02}:{secs:02} {dic['Until Spinn']}"
        else:
            hours = int(nes // 3600)
            mins = int((nes % 3600) // 60)
            return f"{hours:02}:{mins:02} {dic['Hours!']}"
    else: return f"{dic['Spinned']} {count} Kg"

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

RUX = 345
RUY = 240
_RUW_B = 420
_RUH_B = 400
_RW_B = 200
_RH_B = 200
_CEW_B = 120
_CEH_B = 80

COX = 700
COY = 240
_COLOR_W = 320
_COLOR_H = 240
_HIW = 200
_HIH = 115
_CIW = 85
_CIH = 100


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

RUW = _RUW_B
RUH = _RUH_B
RW = _RW_B
RH = _RH_B
CEW = _CEW_B
CEH =_CEH_B

COLOR_W = _COLOR_W
COLOR_H = _COLOR_H
HIW = _HIW
HIH = _HIH
CIW = _CIW
CIH = _CIH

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
    global ANCHO_PANTALLA, ALTO_PANTALLA, CAJA_W, CAJA_H, SLOTS_CAJA_TALLER, CALDERA_W, CALDERA_H, HORNO_W, HORNO_H
    global RUW, RUH ,RW, RH, CEW, CEH, COLOR_W, COLOR_H, HIW, HIH, CIW, CIH
    ANCHO_PANTALLA    = ancho
    ALTO_PANTALLA     = alto
    CAJA_W            = sw(_CAJA_W_BASE)
    CAJA_H            = sh(_CAJA_H_BASE)
    CALDERA_W = sw(_CALDERA_W_BASE)
    CALDERA_H = sh(_CALDERA_H_BASE)
    HORNO_W = sw(_HORNO_W_BASE)
    HORNO_H = sh(_HORNO_H_BASE)
    RUW = sw(_RUW_B)
    RUH = sh(_RUH_B)
    RW = sw(_RW_B)
    RH = sh(_RH_B)
    CEW = sw(_CEW_B)
    CEH = sh(_CEH_B)
    COLOR_W = sw(_COLOR_W)
    COLOR_H = sh(_COLOR_H)
    HIW = sw(_HIW)
    HIH = sh(_HIH)
    CIW = sw(_CIW)
    CIH = sw(_CIH)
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
        # Fixed: Ensure lleno_en is not None before using it
        if not self.lleno or self.lleno_en is None:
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

    def dibujar(self, superficie, recursos, renderer, dic):
        ren = renderer
        s = superficie        
        r = recursos
        uptext = f"{self.upcosta}$" if self.nivel < 3 else "MAX"
        s.blit(r.upgrade, (self.upgrade.x - sw(20), self.upgrade.y - sh(28)))
        s.blit(ren.fuente4.render(uptext, True, (0, 0, 0)), (self.upgrade.x + sw(37), self.upgrade.y + sh(4)))

        o = sw(50)
        oo = sh(55)
        fuenter = ren.fuente5
        tiemtext = fuenter.render((get_caltime(self.lleno_en, self.tiempo, self.tiempo_esp, dic)), True, (0, 0, 0))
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
                
#######################################################################       

class Rueca:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rueca = pygame.Rect(self.x, self.y, sw(_RUW_B) - sw(155), sh(_RUH_B) - sh(220))
        self.cesta = pygame.Rect(self.x + sw(270), self.y + sh(100), sw(_CEW_B) - sw(45), sh(_CEH_B))
        self.arrastrando = False
        self.lleno = False
        self.on = False
        self.estapa = 1     
        self.count_ces = 0
        self.count_tra = 0
        self.tiempo = 60 * ((self.count_tra * 5) + 10)
        self.lleno_en: float | None = None
        self.anim_index = 0
        self.anim_frame_duration = 15
        self.anim_last_update = pygame.time.get_ticks()
    def actualizar(self, estado):
        self.anim_frame_duration = estado.fps
        self.tiempo = 60 * ((self.count_tra * 5) + 10)
        if self.count_ces > 0: self.lleno = True
        if self.count_tra > 0: self.on = True
        if self.lleno_en is None: self.estapa = 1
        else:
            pasa = time.time() - self.lleno_en
            if pasa >= RUCESTAPA1 and self.estapa < 2: self.estapa = 2
            if pasa >= RUCESTAPA2 and self.estapa < 3: self.estapa = 3
            if pasa >= self.tiempo and self.estapa < 4: self.estapa = 4

    def animar(self, recursos, sonidos):
        if not self.on or self.estapa == 4:
            self.anim_index = 0
            self.anim_last_update = pygame.time.get_ticks()
            return recursos.rueda[0]

        ahora = pygame.time.get_ticks()
        if ahora - self.anim_last_update >= self.anim_frame_duration:
            self.anim_last_update = ahora
            self.anim_index += 1
            if self.anim_index >= 7:
                sonidos.reproducir("spinn")
            if self.anim_index >= len(recursos.rueda):
                self.anim_index = 0
        return recursos.rueda[self.anim_index]

    def dibujar(self, s, r, so, ren, dic):
        l, ll = self.rueca.x - sw(80), self.rueca.y - sh(120)
        c, cc = self.cesta.x - sw(20), self.cesta.y
        s.blit(r.tiembar, (self.rueca.x + sw(0), self.rueca.y - sh(130)))

        frame = self.animar(r, so)
        s.blit(frame, (self.x + sw(145), self.y - sh(25)))
        
        if not self.on:
            s.blit(r.ru1, (l, ll))
        else:
            if self.estapa == 2:
                s.blit(r.ru2, (l, ll))
            elif self.estapa == 3:
                s.blit(r.ru3, (l, ll))
            elif self.estapa == 4:
                s.blit(r.ru4, (l, ll))

        if self.lleno: s.blit(r.cesta, (c, cc))
        else: s.blit(r.cesto, (c, cc))
        tiemtext = ren.fuente5.render(get_ructime(self.lleno_en, self.tiempo, self.count_tra, dic), True, (0, 0, 0))
        s.blit(ren.fuente.render(f"{self.count_ces} Kg", True, (0, 0, 0)), (c + sw(40), cc + sh(45)))
        s.blit(tiemtext, (self.rueca.x + sw(50), self.rueca.y -sh(55)))
    

class Colorado:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.colorado = pygame.Rect(self.x, self.y, sw(_COLOR_W) - sw(100), sh(_COLOR_H) - sh(50))
        self.hilo = pygame.Rect(sw(715), sh(275), sw(_HIW) - sw(8), sh(_HIH) - sh(50))
        self.blanc = Colorado.Color("blanc")
        self.roja = Colorado.Color("roja")
        self.azul = Colorado.Color("azul")
        self.amar = Colorado.Color("amar")
        self.hilocolor = None
        self.hilo_count = 0
        self.colist = [self.blanc, self.roja, self.azul, self.amar]
    class Color:
        def __init__(self, color):
            self.color = color
            self.count = 0
            self.arrast = False
            s = sw(_CIW)
            ss = sh(_CIH)
            sss = sh(355)
            p = sw(35)
            pp = sh(40)
            if color == "blanc": self.rect = pygame.Rect(sw(710), sss, s - p, ss - pp)
            elif color == "roja": self.rect = pygame.Rect(sw(760), sss, s - p, ss - pp)
            elif color == "azul": self.rect = pygame.Rect(sw(810), sss, s - p, ss - pp)
            else: self.rect = pygame.Rect(sw(860), sss, s - p, ss - pp)
        def dibujar(self, s, r, f):
            img = None
            txt = None
            if self.color == "blanc": img = r.bucbla
            else:
                if self.count > 0:
                    txt = self.count
                    if self.color == "roja": img = r.bucroja
                    elif self.color == "azul": img = r.bucazul
                    else: img = r.bucama
            if img is not None: 
                s.blit(img, (self.rect.x - sw(20), self.rect.y - sh(18)))
            if txt is not None:    
                s.blit(f.render(f"{txt}", True, (0, 0, 0)), (self.rect.x + sw(13), self.rect.y + sh(27)))

    def dibujar(self, s, r, f):
        s.blit(r.colorado, (self.colorado.x - sw(50), self.colorado.y - sh(20)))

        if self.hilo_count > 0:
            d = sw(4)
            dd = sh(26)
            dest = (self.hilo.x - d, self.hilo.y - dd)
            if self.hilocolor is None:
                s.blit(r.hilo, dest)
            elif self.hilocolor == "blanc": s.blit(r.hilobla, dest)
            elif self.hilocolor == "roja": s.blit(r.hiloroja, dest)
            elif self.hilocolor == "azul": s.blit(r.hiloazul, dest)
            else: s.blit(r.hiloama, dest)
            
        self.blanc.dibujar(s, r, f)
        self.roja.dibujar(s, r, f)
        self.azul.dibujar(s, r, f)
        self.amar.dibujar(s, r, f)
        






            
            
        
        
