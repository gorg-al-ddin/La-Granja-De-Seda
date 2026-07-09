from datetime import datetime as dt 
import random
import time


############################
# Superficie Constantos
############################
BASE_W, BASE_H = 950, 730

ANCHO_PANTALLA = BASE_W
ALTO_PANTALLA  = BASE_H

#################################
# Constantos
#################################
LOCAL_MAX = 30 #reels #No MIN #No DELAY 

ROYAL_MIN = 20
ROYAL_MAX = 60
ROYAL_DELAY = 12 #Horas

DELIV_COST = 300
DELIV_PER = 10 #Per Reel
PORT_DELAY = 24 #Horas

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
        if time.time() - self.apreciado >= PRECIO_TIEMPO:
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

    def dibujar(self, superficie, recursos, fuente):
        s = superficie
        r = recursos
        f = fuente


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
            s.blit(f.render(f"{ac}  $", True, color), (x, y))

            
