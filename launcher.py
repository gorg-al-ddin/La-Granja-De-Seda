import pygame
import json
import os
import logging
import main

# ------------------------------------------
# VERSION
# ------------------------------------------
VERSION = 1.0

# ---------------------------------------------------------------------------
# Logging: this exe is built with console=False, so sys.stdout/sys.stderr
# are None at runtime. Any print() would raise AttributeError and crash.
# Log to a file instead.
# ---------------------------------------------------------------------------
logging.basicConfig(
    filename="launcher_crash.log",
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
)

# ---------------------------------------------------------------------------
# Heartbeat: overwrites launcher_heartbeat.log with the last checkpoint
# reached, flushed to disk immediately. If the launcher freezes, whatever is
# in this file tells us exactly where, since a real hang never reaches the
# next checkpoint to overwrite it.
# ---------------------------------------------------------------------------
import time as _time

_HEARTBEAT_PATH = "launcher_heartbeat.log"

def _heartbeat(tag):
    try:
        with open(_HEARTBEAT_PATH, "w", encoding="utf-8") as _hb:
            _hb.write(f"{_time.time()} {tag}\n")
            _hb.flush()
            os.fsync(_hb.fileno())
    except Exception:
        pass
# --------------------------------
# Constantos
# --------------------------------
BASE_W, BASE_H = 700, 500
ANCHO_PANTALLA, ALTO_PANTALLA = BASE_W, BASE_H

ARCH = "launcher_guardado"
ARCHIVO_GUARDADO = "launcher_saves/" + ARCH + ".json"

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

# --------------------------------
# Languages
# --------------------------------
with open("languages/launch langs.json", "r", encoding="utf-8") as f:
    LANGS = json.load(f)
Eng = LANGS["Eng"]
Esp = LANGS["Esp"]
Han = LANGS["Han"]
IDIOMAS = ["English", "Espanol", "Hanyu"]



# ------------------------------------------
# UI Rects
# ------------------------------------------
rect_salida = pygame.Rect(sw(633), sh(18), sw(41), sh(43))
rect_ajustes = pygame.Rect(sw(276), sh(296), sw(161), sh(55))
rect_juego = pygame.Rect(sw(276), sh(205), sw(161), sh(55))



# ---------------------------------------------
# Clases De Ajustes
# ---------------------------------------------
class Configs:
    def __init__(self):
        self.lists = []

        for i in range(len(main.RESOLUCIONES)):
            col = i % 2
            row  = i // 2
            self.lists.append(self.Config(self, sw(310) + col * sw(110), sh(85) + row * sh(30), main.RESOLUCIONES[i], "resolucion"))
        
        for i in range(len(IDIOMAS)):
            col = i % 2
            row  = i // 2
            self.lists.append(self.Config(self, sw(310) + col * sw(110), sh(160) + row * sh(30), IDIOMAS[i], "lang"))
        
        for i in range(2):
            self.lists.append(self.Config(self, sw(310) + i * sw(110), sh(235), True if i == 0 else False, "sonido"))
            self.lists.append(self.Config(self, sw(310) + i * sw(110), sh(270), True if i == 0 else False, "musica"))
        
        

    class Config:
        def __init__(self, mother, x, y, value, type):
            self.mother = mother 
            self.x = x; self.y = y
            self.value = value
            self.type = type
            self.on = False

            self.rect = pygame.Rect(sw(x), sh(y), sw(20), sh(20))

        def dibujar(self, s, r, t, dic):
            d, dd = sw(15), sh(15)
            if self.on: s.blit(r.este, (sw(self.x - d), self.y - dd))
            else: s.blit(r.esteno, (sw(self.x - d), self.y - dd))
            o = sw(20) if self.type == "resolucion" else (sw(20) if self.type == "lang" else sw(20))
            s.blit(t(f"{self.value}"), sp(self.x + o, self.y))
        
        def actualizar(self, estado, sonidos):
            checkval = (main.ANCHO_PANTALLA, main.ALTO_PANTALLA) if self.type == "resolucion" else (estado.lang if self.type == "lang" else (sonidos.sonido_activado if self.type == "sonido" else sonidos.musica_activada))
            self.on = True if self.value == checkval else False






class ConfigJuego:
    def __init__(self):
        self.escribiendo = False
        self.texto = ""
        self.anadir_rect = pygame.Rect(sw(216), sh(65), sw(51), sh(50))
        self.texto_rect = pygame.Rect(sw(275), sh(75), sw(240), sh(30))

        self._actualizar_list()

    class Granja:
        def __init__(self, x, y, nombre):
            self.nombre = nombre
            self.rect = pygame.Rect(x, y, sw(280), sh(30))
            self.rm_rect = pygame.Rect(x + sw(289), y + sh(3), sw(24), sh(26))

        def dibujar(self, s, r, t):
            d, dd = sw(45), sh(125)
            s.blit(r.cuenta_bar, (self.rect.x - d, self.rect.y - dd)); s.blit(t(f"{self.nombre}"), (self.rect.x + sw(65), self.rect.y + sh(8)))

    def anadir_granja(self, estado):
        main.ARCH = self.texto; self.texto = ""; self.escribiendo = False
        estado.sala = "lanzar_juego"

    def dibujar(self, s, r, t, dic):
        self._dibujar_anadir(s, r, t, dic)
        for granja in self.granja_list: granja.dibujar(s, r, t)
    
    def _dibujar_anadir(self, s, r, t, dic):
        s.blit(r.anadir_bar, sp(170, -50))
        if not self.escribiendo and len(self.texto) < 1:
            s.blit(t(dic["Anadir Granja"]), sp(290, 85))
        else:
            pointer = "|" if pygame.time.get_ticks() % 1000 < 500 else ""
            s.blit(t(self.texto), sp(290, 85))
            if self.escribiendo:
                s.blit(t(pointer), sp(290 + t(self.texto).get_width(), 85))
    
    def _actualizar_list(self):
        self.granja_list = [self.Granja(sw(235), sh(145) + i * sh(40), f"{cuenta.split('.json')[0]}") for i, cuenta in enumerate(os.listdir("saves")) if cuenta.endswith(".json")]

# ---------------------------------------
# Recursos
# ---------------------------------------
class Recursos:
    def __init__(self):
        
        def cargar_imagen(ruta, tamanio=None, alfa=False):
            img = pygame.image.load(f"launch assets/{ruta}.png").convert_alpha() if alfa else pygame.image.load(f"launch assets/{ruta}.png")
            return pygame.transform.scale(img, tamanio) if tamanio else img
        

        self.menu = cargar_imagen("menu", (ANCHO_PANTALLA, ALTO_PANTALLA))
        self.menu_vacio = cargar_imagen("menu vacio", (ANCHO_PANTALLA, ALTO_PANTALLA))
        
        self.este = cargar_imagen("este", (sw(50), sh(50)), alfa=True)
        self.esteno = cargar_imagen("esteno", (sw(50), sh(50)), alfa=True)

        self.anadir_bar = cargar_imagen("anadir bar", (sw(400), sh(300)), alfa=True)
        self.cuenta_bar = cargar_imagen("cuenta bar", (sw(400), sh(300)), alfa=True)
        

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

            if self._mixer_available:
                try:
                    self._sonidos = {
                        "click": pygame.mixer.Sound("sounds/click.wav")
                    }

                except Exception:
                    self._mixer_available = False
                    self.sonidos = {}
            else: 
                self.sonidos = {}

            self.sonido_activado = True
            self.musica_activada = True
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

# ------------------------------------
# Estado
# ------------------------------------
class Estado:
    def __init__(self):
        self.sala = "menu"
        self.lang = "English"
        self.diccionario = {}

        self.configs = Configs()
        self.config_juego = ConfigJuego()

    def actualizar_diccionario(self):
        if self.lang == "English":
            self.diccionario = Eng
        elif self.lang == "Espanol":
            self.diccionario = Esp
        elif self.lang == "Hanyu":
            self.diccionario = Han 

    # ------------------------------------------------------------------
    # Guardar
    # ------------------------------------------------------------------
    def a_dict(self) -> dict:
        return {
            "lang": self.lang,
            "resolucion": (main.ANCHO_PANTALLA, main.ALTO_PANTALLA)
        }

    # ------------------------------------------------------------------
    # Cargar
    # ------------------------------------------------------------------
    def construir_desde_guardado(self, datos: dict):
        self.lang = datos.get("lang", "English")
        main.ANCHO_PANTALLA, main.ALTO_PANTALLA = datos.get("resolucion", (main.ANCHO_PANTALLA, main.ALTO_PANTALLA))



# ------------------------------------
# Renderizador
# ------------------------------------
class Renderizador:
    def __init__(self, superficie: pygame.Surface, recursos: Recursos):
        self.superficie, self.recursos = superficie, recursos
        self.fuente = pygame.font.Font(None, sh(36))
        self.fuente_peq = pygame.font.Font(None, sh(24))

    def _texto(self, texto, color=(0, 0, 0)):
        return self.fuente.render(texto, True, color)
    def _texto_peq(self, texto, color=(0, 0, 0)):
        return self.fuente_peq.render(texto, True, color)

    def dibujar_menu(self, estado: Estado):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.menu, (0, 0))
        s.blit(self._texto(dic["Jugar"]), sp(330, 220))
        s.blit(self._texto(dic["Ajustes"]), sp(310, 310))
        s.blit(self._texto_peq(f'{dic["Version: "]} {VERSION}'), sp(300, 370))

    def dibujar_ajustes(self, estado: Estado):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.menu_vacio, (0, 0))
        s.blit(self._texto_peq(f'{dic["Version: "]} {VERSION}'), sp(300, 370))

        s.blit(self._texto_peq(dic["Resolucion: "]), sp(210, 85))
        s.blit(self._texto_peq(dic["Idioma: "]), sp(210, 160))
        s.blit(self._texto_peq(dic["Sonido: "]), sp(210, 235))
        s.blit(self._texto_peq(dic["Musica: "]), sp(210, 270))
        for con in estado.configs.lists: con.dibujar(s, r, self._texto_peq, dic)
    
    def dibujar_juego_menu(self, estado: Estado):
        s, r = self.superficie, self.recursos
        dic = estado.diccionario
        s.blit(r.menu_vacio, sp(0, 0))

        estado.config_juego.dibujar(s, r, self._texto_peq, dic)



        

        
        




# ---------------------------------------------------------------------------
# Guardar / cargar
# ---------------------------------------------------------------------------

def guardar_juego(estado: Estado, sonidos: Sonidos):
    datos = estado.a_dict()
    datos["sonido"] = sonidos.sonido_activado
    datos["musica"] = sonidos.musica_activada

    directorio = os.path.dirname(ARCHIVO_GUARDADO)
    if directorio:
        os.makedirs(directorio, exist_ok=True)

    with open(ARCHIVO_GUARDADO, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4)


def cargar_juego() -> dict:
    if os.path.exists(ARCHIVO_GUARDADO):
        with open(ARCHIVO_GUARDADO, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "lang": "English",
        "sonido": True, "musica": True,
        "resolucion": (main.ANCHO_PANTALLA, main.ALTO_PANTALLA)
    }


# -------------------------------------------
# Entrada
# -------------------------------------------
class Entrada:
    def click(self, pos, estado: Estado, sonidos: Sonidos):
        if estado.sala == "menu": self._click_menu(pos, estado, sonidos)
        elif estado.sala == "ajustes": self._click_ajustes(pos, estado, sonidos)
        elif estado.sala == "juego_menu": self._click_juego_menu(pos, estado, sonidos)
    

    def _click_menu(self, pos, estado, sonidos):
        global corriendo
        if rect_salida.collidepoint(pos):
            sonidos.reproducir("click")
            guardar_juego(estado, sonidos)
            corriendo = False
        elif rect_ajustes.collidepoint(pos): sonidos.reproducir("click"); estado.sala = "ajustes"
        elif rect_juego.collidepoint(pos): sonidos.reproducir("click"); estado.sala = "juego_menu"
        
    
    def _click_ajustes(self, pos, estado, sonidos):
        if rect_salida.collidepoint(pos): sonidos.reproducir("click"); estado.sala = "menu"
        for con in estado.configs.lists:
            if con.rect.collidepoint(pos):
                sonidos.reproducir("click")
                if con.type == "resolucion":
                    main.ANCHO_PANTALLA, main.ALTO_PANTALLA = con.value
                elif con.type == "lang":   estado.lang = con.value
                elif con.type == "sonido": sonidos.sonido_activado = con.value
                elif con.type == "musica": sonidos.musica_activada = con.value
    def _click_juego_menu(self, pos, estado, sonidos):
        if rect_salida.collidepoint(pos): sonidos.reproducir("click"); estado.sala = "menu"
        elif estado.config_juego.anadir_rect.collidepoint(pos): sonidos.reproducir("click"); estado.config_juego.anadir_granja(estado)
        elif estado.config_juego.texto_rect.collidepoint(pos): estado.config_juego.escribiendo = True; return
        for acc in estado.config_juego.granja_list:
            if acc.rect.collidepoint(pos): sonidos.reproducir("click"); main.ARCH = acc.nombre; estado.sala = "lanzar_juego"
            elif acc.rm_rect.collidepoint(pos): sonidos.reproducir("click"); os.remove(f"saves/{acc.nombre}.json"); estado.config_juego.granja_list.remove(acc)
        estado.config_juego.escribiendo = False 


  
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

    datos_guardados = cargar_juego()
    sonidos.sonido_activado = datos_guardados.get("sonido", True)
    sonidos.musica_activada = datos_guardados.get("musica", True)

    estado = Estado()
    estado.construir_desde_guardado(datos_guardados)

    renderizador = Renderizador(pantalla, recursos)
    entrada = Entrada()


    # --------------------------
    while corriendo:
        _heartbeat("loop_start")
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                guardar_juego(estado, sonidos)
                corriendo = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                _heartbeat("entrada_click")
                entrada.click(evento.pos, estado, sonidos)
            if estado.sala == "juego_menu" and estado.config_juego.escribiendo: 
                if evento.type  == pygame.TEXTINPUT:
                    estado.config_juego.texto += evento.text
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_BACKSPACE:
                        estado.config_juego.texto = estado.config_juego.texto[:-1]
                    elif evento.key == pygame.K_RETURN:
                        estado.config_juego.escribiendo = False

        # -------------
        # Actualizar
        # -------------
        _heartbeat("actualizar")
        estado.actualizar_diccionario()
        sonidos.actualizar_musica()
        for con in estado.configs.lists: con.actualizar(estado, sonidos)
        estado.config_juego._actualizar_list()


        # -------
        # Dibujar --------------------------------------------
        # -------
        _heartbeat("dibujar")
        if estado.sala == "menu": renderizador.dibujar_menu(estado)
        elif estado.sala == "ajustes": renderizador.dibujar_ajustes(estado)    
        elif estado.sala == "juego_menu": renderizador.dibujar_juego_menu(estado)


        _heartbeat("tick_update")
        reloj.tick(30)
        pygame.display.update()

        # -------------------------------------------------------------
        # Hand off to main.py, then reclaim the display and music once
        # it returns, since main.py leaves both in its own state.
        # -------------------------------------------------------------
        if estado.sala == "lanzar_juego":
            _heartbeat("pre_launch_stop_music")
            if sonidos._mixer_available:
                pygame.mixer.music.stop()

            _heartbeat("main_principal_start")
            main.principal()
            _heartbeat("main_principal_returned")

            # main.py has returned: reclaim the display at the launcher's
            # own resolution (main.py may have changed it) and re-point
            # the renderer at the fresh surface.
            pantalla = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
            pygame.display.set_caption("La Granja De Seda")
            renderizador.superficie = pantalla

            # Restart the launcher's own music (main.py already stopped
            # its own track before returning).
            _heartbeat("reload_launcher_music")
            if sonidos._mixer_available:
                try:
                    pygame.mixer.music.load("musics/light music.mp3")
                    pygame.mixer.music.play(-1)
                    pygame.mixer.music.set_volume(0.25)
                except Exception:
                    pass

            estado.sala = "menu"


if __name__ == "__main__":
    prinicipal()
                