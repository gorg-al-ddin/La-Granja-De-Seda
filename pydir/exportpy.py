from datetime import datetime as dt 
import random
import time
import pygame


############################
# Superficie Constantos
############################
BASE_W, BASE_H = 950, 730

ANCHO_PANTALLA = BASE_W
ALTO_PANTALLA  = BASE_H

#################################
# Constantos
#################################
LOCAL_MAX = 30 #reels #No MIN
LOCAL_DELAY = 0

ROYAL_MIN = 20
ROYAL_MAX = 60
ROYAL_DELAY = 6 * 3600 #Horas

DELIV_COST = 300
DELIV_PER = 10 #Per Reel
PORT_DELAY = 24 * 3600 #Horas

###############################
# Scalers
###############################
def sx():
    """Horizontal scale: screen / design."""
    return ANCHO_PANTALLA / BASE_W

def sy():
    """Vertical scale: screen / design."""
    return ALTO_PANTALLA / BASE_H

def sw(w):
    return int(w * sx())

def sh(h):
    return int(h * sy())


####################
# Listas De Precios
####################
PRECIO_TIEMPO = 300 #secs
LIM_LOCAL = (10, 20)
LIM_ROYAL = (20, 30)
LIM_PORT = (30, 40)

def limit_por_tiempo():
    hour = dt.now().hour
    if 9 <= hour <= 14:
        return (12, 24), (24, 36), (28, 40)
    elif 14 <= hour <= 17:
        return (10, 20), (16, 28), (32, 44)
    elif 17 <= hour <= 20:
        return (8, 16), (20, 30), (36, 50)
    elif 20 <= hour <= 23:
        return (10, 22), (24, 32), (48, 60)
    return LIM_LOCAL, LIM_ROYAL, LIM_PORT   



######################################
# Init Scale
######################################
def init_scale(ancho, alto):
    global ANCHO_PANTALLA, ALTO_PANTALLA
    ANCHO_PANTALLA = ancho
    ALTO_PANTALLA = alto



###########################################
# Clases De Preciendo
###########################################
class PrecioSedas:
    def __init__(self):
        
        self._apreciando()
        ###############
        self._get_prev()
        ###############
        self._get_dict()
        ###############
        self.apreciado = time.time()

    def Apreciar(self, precio_tiempo):
        if time.time() - self.apreciado >= precio_tiempo:
            self._get_prev()
            self._apreciando()
            self._get_dict()
            self.apreciado = time.time()

    def _apreciando(self):
        lim_local, lim_royal, lim_port = limit_por_tiempo()

        ###########################################################
        self.blanc_local = random.randint(lim_local[0], lim_local[1]) + round(random.random(), 1)
        self.blanc_royal = random.randint(lim_royal[0], lim_royal[1]) + round(random.random(), 1)
        self.blanc_port = random.randint(lim_port[0], lim_port[1]) + round(random.random(), 1)
        ############################################################
        self.roja_local = random.randint(lim_local[0], lim_local[1]) + round(random.random(), 1)
        self.roja_royal = random.randint(lim_royal[0], lim_royal[1]) + round(random.random(), 1)
        self.roja_port = random.randint(lim_port[0], lim_port[1]) + round(random.random(), 1)
        ############################################################
        self.azul_local = random.randint(lim_local[0], lim_local[1]) + round(random.random(), 1)
        self.azul_royal = random.randint(lim_royal[0], lim_royal[1]) + round(random.random(), 1)
        self.azul_port = random.randint(lim_port[0], lim_port[1]) + round(random.random(), 1)
        #############################################################
        self.amar_local = random.randint(lim_local[0], lim_local[1]) + round(random.random(), 1)
        self.amar_royal = random.randint(lim_royal[0], lim_royal[1]) + round(random.random(), 1)
        self.amar_port = random.randint(lim_port[0], lim_port[1]) + round(random.random(), 1)

    def _get_dict(self):
        self.precios = {
            "blanc_local": self.bl_prev,
            "blanc_royal": self.br_prev,
            "blanc_port": self.bp_prev,
            ##############################
            "roja_local": self.rl_prev,
            "roja_royal": self.rr_prev,
            "roja_port": self.rp_prev,
            ##############################
            "azul_local": self.al_prev,
            "azul_royal": self.ar_prev,
            "azul_port": self.ap_prev,
            ##############################
            "amar_local": self.aml_prev,
            "amar_royal": self.amr_prev,
            "amar_port": self.amp_prev
            }

    def _get_prev(self):
        ##############################
        self.bl_prev = self.blanc_local
        self.br_prev = self.blanc_royal
        self.bp_prev = self.blanc_port
        ##############################
        self.rl_prev = self.roja_local
        self.rr_prev = self.roja_royal
        self.rp_prev = self.roja_port
        ##############################
        self.al_prev = self.azul_local
        self.ar_prev = self.azul_royal
        self.ap_prev = self.azul_port
        ##############################
        self.aml_prev = self.amar_local
        self.amr_prev = self.amar_royal
        self.amp_prev = self.amar_port
        ##############################

    def dibujar(self, superficie, recursos, fuentegr, fuentepq):
        s = superficie
        r = recursos
        fg = fuentegr
        fq = fuentepq


        for i, (nombre, prev) in enumerate(self.precios.items()):
            ac = getattr(self, nombre) 

            col = i % 3
            row = i // 3

            x = sw(240) + col * sw(246)
            y = sh(330) + row * sh(90)   

            ac = float(ac)
            prev = float(prev)
            if ac > prev: color = (0, 200, 0)
            elif ac == prev: color = (0, 0, 0)
            elif ac < prev: color = (200, 0, 0)
            s.blit(fg.render(f"{ac}  $", True, (0, 0, 0)), (x, y))
            sign = "+" if ac > prev else "-"
            s.blit(fq.render(f"({sign} {round(abs(ac - prev), 1)})", True, color), (x + sw(90), y + sh(20)))


class ExportRects:
    def __init__(self, precio_sedas):
        self.ps = precio_sedas
        self.rects = []
        self.rects_dict = {}
        self._const_rects()
        self._get_dict()

        self.delayers = []
    class ExportDelay:
        def __init__(self, Mother, num, precio):
            self.mother = Mother

            self.dueda = 0
            self.exportado = False
            self.exportado_en = None


            self.num = num
            self.precio = precio
            self.lugar = None
            self.delay = 0

        def hacer_export(self, estado, pos, sonidos):

            sedas = 0
            if 0 <= self.num <= 2: sedas = estado.sedas_blanc; s = "sb"
            elif 3 <= self.num <= 5: sedas = estado.sedas_roja; s = "sr"
            elif 6 <= self.num <= 8: sedas = estado.sedas_azul; s = "sa"
            elif 9 <= self.num <= 11: sedas = estado.sedas_amar; s = "sam"

            min_sedas = 1
            max_sedas = 999
            deliv = 0
            if self.num == 0 or self.num == 3 or self.num == 6 or self.num == 9: self.lugar = "local"; max_sedas = LOCAL_MAX
            elif self.num == 1 or self.num == 4 or self.num == 7 or self.num == 10: self.lugar = "royal"; min_sedas = ROYAL_MIN; max_sedas = ROYAL_MAX
            elif self.num == 2 or self.num == 5 or self.num == 8 or self.num == 11: self.lugar = "port"; deliv = DELIV_COST + sedas * DELIV_PER

            prev_royal = [pe for pe in self.mother.delayers if pe.lugar == "royal"]
            if self.lugar == "royal" and len(prev_royal) > 1: sonidos.reproducir("error"); return False
            if sedas < min_sedas or estado.dinero < deliv: sonidos.reproducir("error"); return False

            if self.lugar == "local": self.delay = LOCAL_DELAY
            elif self.lugar == "royal": self.delay = ROYAL_DELAY
            elif self.lugar == "port": self.delay = PORT_DELAY

            if sedas >= max_sedas: 
                sedas = max_sedas
            if s == "sb": estado.sedas_blanc -= sedas
            elif s == "sr": estado.sedas_roja -= sedas
            elif s == "sa": estado.sedas_azul -= sedas
            elif s == "sam": estado.sedas_amar -= sedas
            self.dueda = sedas * self.precio
            estado.dinero -= deliv
            
            sonido = None
            if self.lugar == "royal": sonido = "royal horn"
            elif self.lugar == "port": sonido = "port horn"
            self.exportado = True; self.exportado_en = time.time()
            if sonido: sonidos.reproducir(sonido)
            return True

    def _const_rects(self):
        for i in range(12):
            col = i % 3
            row = i // 3

            x = sw(185) + col * sw(245)
            y = sh(325) + row * sh(95)
            rect = pygame.Rect(x, y, sw(45), sh(40))
            self.rects.append(rect)

    def _get_dict(self):
        for i, (nombre, prev) in enumerate(self.ps.precios.items()):
            self.rects_dict[i] = getattr(self.ps, nombre)
        
        
    def get_rect_precio(self, pos):
        self._get_dict()
        for i, r in enumerate(self.rects):
            if r.collidepoint(pos): return self.rects_dict[i], i
        return None, None
            
    def Exportar(self, estado, pos, sonidos):
        precio, num = self.get_rect_precio(pos)
        if precio is None: return
        export_delay = self.ExportDelay(self, num, precio)
        # Only add to list if hacer_export succeeds
        if export_delay.hacer_export(estado, pos, sonidos):
            self.delayers.append(export_delay)

    
    def actualizar(self, estado, sonidos):
        for exp in self.delayers.copy():
            if exp.exportado and exp.exportado_en is not None:
                delay = exp.delay
                pasa = time.time() - exp.exportado_en
                if pasa >= delay:
                    estado.dinero += exp.dueda; sonidos.reproducir("sell")
                    self.delayers.remove(exp)


def get_exp_tiempo(exp_en, delay):
    if exp_en is None: return

    nes = (exp_en + delay) - time.time()
    if nes >= 0:
        if nes >= 3600:
            hours = int(nes // 3600)
            mins = int((nes % 3600) // 60)
            return f"{hours:02}:{mins:02}"
        else: 
            mins = int(nes // 60)
            secs = int(nes % 60)
            return f"{mins:02}:{secs:02}"
            
            
