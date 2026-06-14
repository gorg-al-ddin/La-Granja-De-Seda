import pygame as p
import json as js
import os

p.init()
p.font.init()
p.mixer.init()
font = p.font.Font(None, 26)
font2 = p.font.Font(None, 20)
clock = p.time.Clock()
screen = p.display.set_mode((950, 730))







#musicas y sonidos
p.mixer.music.load('morghesahar.mp3')
p.mixer.music.play(-1)
p.mixer.music.set_volume(0.25)

click = p.mixer.Sound('click.wav')
plant = p.mixer.Sound('plant.wav')
cut = p.mixer.Sound('cut.wav')
mature = p.mixer.Sound('mature.wav')
error = p.mixer.Sound('error.wav')
sell = p.mixer.Sound('sell.wav')
horn = p.mixer.Sound('horn.wav')


def plays(sound):
    if sonido:
        sound.play()



#room
B = p.image.load('granja.png')
background = p.transform.scale(B, (950, 730))
shearpng = p.image.load('shears.png').convert_alpha()
shearpng = p.transform.scale(shearpng, (80, 80))
semipng = p.image.load('semilla.png').convert_alpha()
semipng = p.transform.scale(semipng, (80, 75))
n0png = p.image.load('nivel0.png')
n0png = p.transform.scale(n0png, (57, 63))
n1png = p.image.load('nivel1.png').convert_alpha()
n1png = p.transform.scale(n1png, (60, 60))
n2png = p.image.load('nivel2.png').convert_alpha()
n2png = p.transform.scale(n2png, (100, 100))
n3png = p.image.load('nivel3.png').convert_alpha()
n3png = p.transform.scale(n3png, (120, 120))
hojaspng = p.image.load('hojas.png').convert_alpha()
hojaspng = p.transform.scale(hojaspng, (50, 50))

#config
configpng = p.image.load('config.png').convert_alpha()
configpng = p.transform.scale(configpng, (600, 300))
son = p.image.load('sonido on.png').convert_alpha()
soff = p.image.load('sonido off.png').convert_alpha()
mon = p.image.load('musica on.png').convert_alpha()
moff = p.image.load('musica off.png').convert_alpha()

w = 200
h = 140
son = p.transform.scale(son, (w, h))
soff = p.transform.scale(soff, (w, h))
mon = p.transform.scale(mon, (w, h))
moff = p.transform.scale(moff, (w, h))

#room1
tiendapng = p.image.load('tienda.png')
tiendapng = p.transform.scale(tiendapng, (950, 730))

#room2
habpng = p.image.load('habitacion.png')
habpng = p.transform.scale(habpng, (950, 730))


guardado = 'guardado.json'
def guardar(datos):
    with open(guardado, 'w', encoding='utf-8') as archivo:
        js.dump(datos, archivo, indent=4)

def cargar():
    global datos
    if os.path.exists(guardado):
            with open(guardado, 'r', encoding='utf-8') as archivo:
                datos = js.load(archivo)

datos = {
    'seeds': 14,
    'plots': [],
    'resboxes': 0,
    'dinero': 100,
    'hojascount': 0,
    'sonido': True,
    'musica': True
    }

cargar()
dinero = datos['dinero']
sonido = datos['sonido']
musica = datos['musica']





#rects
habitarect = p.Rect(825, 355, 77, 70)
tiendarect = p.Rect(825, 439, 77, 70)
truck = p.Rect(820, 165, 85, 60)
confirect = p.Rect(705, 53, 40, 40)
sonirect = p.Rect(430, 190, 100, 30)
musirect = p.Rect(sonirect.x, sonirect.y + 70, sonirect.width, sonirect.height)
atras = p.Rect(645, 338, 90, 30)
shears = p.Rect(810, 60, 80, 80)
shdragg = False
resbox = p.Rect(380, 140, 500, 180)
yard = p.Rect(40, 140, 300, 415)

#room1rects
puerta = p.Rect(860, 170, 90, 390)
semilla = p.Rect(380, 250, 150, 110)
hoja = p.Rect(185, 50, 165, 135)

#room2rects
volver2 = p.Rect(20, 30, 230, 70)

#configurar funcs
def llevar_hojas():
    global datos
    global resboxes
    global dinero
    global hojas
    lleva_precio = 20 + len(resboxes)
    if (len(hojas) + len(resboxes)) <= 27:
        if dinero >= lleva_precio and len(resboxes) > 0:
            dinero -= lleva_precio
            plays(horn)
            start = len(hojas)
            for n in range(len(resboxes)):
                i = start + n
                coli = i // 9
                rowi = i % 9
                hojas.append(
                    Hojacaja(
                        100 + 40 * coli,
                        160 + 40 * rowi)
                    )
        resboxes.clear()


    else:
        plays(error)
def configurar():
    d = 15
    dd = 43
    if sonido:
        screen.blit(son, (sonirect.x - d, sonirect.y - dd))
    else:
        screen.blit(soff, (sonirect.x - d, sonirect.y - dd))
    if musica:
        screen.blit(mon, (musirect.x - d, musirect.y - dd))
    else:
        screen.blit(moff, (musirect.x - d, musirect.y - dd))

#lists
seeds = []
plots = []
resboxes = []
hojas = []






#rooms deves
def tiendaspawn():
    screen.blit(tiendapng, (0, 0))
    screen.blit(dintext, (840, 40))
    screen.blit(seedtext, (200, 675))
    screen.blit(hojatext, (357, 675))
def tienda():
    global room
    global dinero
    semilla_precio = 4
    hoja_precio = 1
    if puerta.collidepoint(event.pos):
        room = 'granja'
        plays(click)
    if hoja.collidepoint(event.pos):
        if len(resboxes) > 0:
            plays(sell)
            dinero += hoja_precio
            del resboxes[-1]
        else:
            plays(error)
    if semilla.collidepoint(event.pos):
        if dinero >= semilla_precio and len(seeds) < 14:
            plays(sell)
            dinero -= semilla_precio
            i = len(seeds)
            col = i // 2
            row = i % 2
            seeds.append(Plot(460 + col * 45, 205 + row * 50))
        else:
            plays(error)

    
def habitacionspawn():
    screen.blit(habpng, (0, 0))
    screen.blit(dintext, (440, 62))
    screen.blit(hojatext2, (570, 60))
    for h in hojas:
        h.spawn()
def habitaciondown():
    global room
    if volver2.collidepoint(event.pos):
        room = 'granja'
        plays(click)















class Plot:
    def __init__(self, x, y):
        self.stage = 0
        self.timer = 0
        self.x = x
        self.y = y
        self.planted = False
        dragging = False
        self.full = False
        self.rect = p.Rect(self.x, self.y, 25, 25)
        self.field = p.Rect(self.x, self.y, 55, 65)
        self.resplot = p.Rect(self.x, self.y, 40, 35)
    def spawn(self):
        if self.stage == 0 and self.planted:
            screen.blit(n0png, (self.field.x, self.field.y))
        elif self.stage == 1:
            screen.blit(n1png, (self.x, self.y - 5))
        elif self.stage == 2:
            screen.blit(n2png, (self.x - 20, self.y - 20))
        elif self.stage == 3:
            screen.blit(n3png, (self.x - 28, self.y - 45))
        if self.timer == maxt:
            plays(mature)
    def spawnseed(self):
        screen.blit(semipng, (self.rect.x - 30, self.rect.y - 26))
    def spawnres(self):
        screen.blit(hojaspng, (self.resplot.x - 10, self.resplot.y - 10))
###############################################
class Hojacaja:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = p.Rect(self.x, self.y, 25, 25)
    def spawn(self):
        screen.blit(hojaspng, (self.x - 15, self.y - 15))


#########################################


for i in range(datos['hojascount']):
    coli = i // 9
    rowi = i % 9
    hojas.append(
        Hojacaja(
            100 + 40 * coli,
            160 + 40 * rowi)
        )










#############################
for col in range(4):
    for row in range(6):
        plots.append(
            Plot(
                105 + col * 71,
                165 + row * 75)
            )

for i in range(datos['resboxes']):
    col = i // 5
    row = i % 5
    resboxes.append(
        Plot(
            460 + 50 * col,
            370 + 50 * row)
        )
        

if len(datos['plots']) > 0:
    for i, data in enumerate(datos['plots']):
        plots[i].stage = data['stage']
        plots[i].timer = data['timer']
        plots[i].planted = data['planted']
        



for i in range(datos['seeds']):
    col = i // 2
    row = i % 2
    seeds.append(
        Plot(
            460 + col * 45,
            205 + row * 50)
        )
                






                                            #:)



maxt = 2000
a = sum(1 for box in resboxes if box.full)
selected = None
running = True
room = 'granja'
config = False
#########################################################################################################################
while running:
    
    dintext = font.render(f'{dinero}$', True, (200, 200, 0))
    seedtext = font.render(f'{len(seeds)}', True, (200, 200, 0))
    hojatext = font.render(f'{len(resboxes)} cajas', True, (200, 200, 0)) 
    hojatext2 = font.render(f'{len(hojas)} hojas', True, (200, 200, 0))


########################    
    for event in p.event.get():
        if event. type == p.QUIT:
            datos = {
        'seeds': len(seeds),
        'resboxes': len(resboxes),
        'hojascount': len(hojas),
        'dinero': dinero,
        'sonido': sonido,
        'musica': musica,
        'plots': [
            {
                'stage': pl.stage,
                'timer': pl.timer,
                'planted': pl.planted
            }
            for pl in plots
        ]
        }
            guardar(datos)
            running = False
######################################            
        if event. type == p.MOUSEBUTTONDOWN:
            print(event.pos)
            if room == 'habitacion':
                habitaciondown()
            elif room == 'tienda':
                tienda()
            elif config and sonirect.collidepoint(event.pos):
                sonido = not sonido
                plays(click)
            elif config and musirect.collidepoint(event.pos):
                plays(click)
                musica = not musica
            elif config and atras.collidepoint(event.pos):
                plays(click)
                config = not config                
            elif room == 'granja' and not config:
                if habitarect.collidepoint(event.pos):
                    room = 'habitacion'
                    plays(click)
                if tiendarect.collidepoint(event.pos):
                    room = 'tienda'
                    plays(click)
                if truck.collidepoint(event.pos):
                    llevar_hojas()
                if confirect.collidepoint(event.pos):
                    config = not config
                    plays(click)
            
                for seed in seeds:
                    if seed.rect.collidepoint(event.pos):
                        selected = seed
                        seed.dragging = True
                        x = selected.rect.x
                        y = selected.rect.y

                if shears.collidepoint(event.pos):
                    shdragg = True

        elif event. type == p.MOUSEMOTION:
            if room == 'granja' and not config:
                if selected and selected.dragging:
                    selected.rect.center = event.pos
                if shdragg:
                    shears.center = event.pos
                    for plot in plots:
                        if plot.stage == 3:
                            if plot.field.colliderect(shears):
                                if len(resboxes) < 30:
                                    plot.planted = False
                                    plays(cut)
                                    plot.timer = 0
                                    plot.stage = 0
                                    i = len(resboxes)
                                    colo = i // 5
                                    rowo = i % 5
                                    resboxes.append(Plot(460 + 50 * colo , 370 + 50 * rowo))
                            
                            

        elif event. type == p.MOUSEBUTTONUP:
            if room == 'granja' and not config:
                if selected:
                    for pl in plots:
                        if pl.field.colliderect(selected.rect) and not pl.planted:
                            pl.planted = True
                            plays(plant)
                            try:
                                seeds.remove(selected)
                            except ValueError:
                                continue
                    selected.dragging = False
                    selected.rect.x = x
                    selected.rect.y = y
                    selected = None





                shdragg = False
                shears.x = 810
                shears.y = 60


                                                                                              #:)

##################
    for pl in plots:
        if pl.planted:
            pl.timer += 1

            if pl.timer > 300:
                pl.stage = 1
            if pl.timer > 1000:
                pl.stage = 2
            if pl.timer > maxt:
                pl.stage = 3



    #######
    #        #
    #######
                
#sonidos y musica
    if not musica:
        p.mixer.music.pause()
    else:
        p.mixer.music.unpause()
    






    #graficos
    if room == 'tienda':
        tiendaspawn()

    if room == 'habitacion':
        habitacionspawn()

    if room == 'granja':
        
        screen.blit(background, (0, 0))
        
        screen.blit(dintext, (250, 65))
        screen.blit(seedtext, (590, 65))
        screen.blit(hojatext, (420, 65))
        
        
        #semillas
        for s in seeds:
            s.spawnseed()
        #plantar
        for pl in plots:
            pl.spawn()
        #hojar
        for rb in resboxes:
            rb.spawnres()



        screen.blit(shearpng, (shears.x, shears.y))                                                                        #:)

    if config:
        screen.blit(configpng, (200, 100))
        configurar()
 
    clock.tick(30)
    p.display.update()
