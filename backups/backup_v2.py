import pygame as p
import json as js
import os

p.init()
p.font.init()
font = p.font.Font(None, 26)
font2 = p.font.Font(None, 20)
clock = p.time.Clock()
screen = p.display.set_mode((950, 730))





#imagenes
img = p.image.load('logo.png')
img = p.transform.scale(img, (400, 240))
llevarpng = p.image.load('logo de llevar.png')
llevarpng = p.transform.scale(llevarpng, (200, 100))
salapng = p.image.load('logo de sala.png')
salapng = p.transform.scale(salapng, (200, 130))
tiendapng = p.image.load('logo de tienda.png')
tiendapng = p.transform.scale(tiendapng, (200, 130))
tallerpng = p.image.load('logo de taller.png')
tallerpng = p.transform.scale(tallerpng, (200, 130))
llevarect = p.Rect(40, 615, 200, 100)
salarect = p.Rect(255, 585, 200, 130)
tiendarect = p.Rect(470, 585, 200, 130)
tallerect = p.Rect(685, 585, 200, 130)
#room1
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
    'seeds': 24,
    'plots': [],
    'resboxes': [],
    'dinero': 100
    }

cargar()
dinero = datos['dinero']





buy1 = p.Rect(460, 10, 120, 30)
precio1 = 4
shears = p.Rect(400, 10, 30, 30)
shdragg = False
resbox = p.Rect(380, 140, 500, 180)
yard = p.Rect(40, 140, 300, 415)

seeds = []
plots = []
resboxes = []

#rooms
def habitacion():
    screen.blit(habpng, (0, 0))














class Plot:
    def __init__(self, x, y):
        self.stage = 0
        self.timer = 0
        self.x = x
        self.y = y
        self.full = False
        self.planted = False
        dragging = False
        self.rect = p.Rect(self.x, self.y, 30, 15)
        self.field = p.Rect(self.x, self.y, 60, 30)
        self.resplot = p.Rect(self.x, self.y, 70, 22)
    def spawn(self):
        if self.stage == 0:
            p.draw.rect(screen, (120, 80, 40), self.field)
        elif self.stage == 1:
            p.draw.circle(screen, (0, 100, 0), self.rect.center, 10)
        elif self.stage == 2:
            p.draw.circle(screen, (0, 150, 0), self.rect.center, 15)
        elif self.stage == 3:
            p.draw.circle(screen, (0, 220, 0), self.rect.center, 20)
    def spawnseed(self):
        p.draw.rect(screen, (180, 180, 20), self.rect)
    def spawnres(self):
        if not self.full:
            p.draw.rect(screen, (70, 130, 100), self.resplot)
        elif self.full:
            p.draw.rect(screen, (0, 250, 0), self.resplot)



for col in range(4):
    for row in range(6):
        plots.append(
            Plot(
                60 + col * 70,
                160 + row * 70)
            )

for col in range(6):
    for row in range(4):
        resboxes.append(
            Plot(
                390 + 80 * col,
                160 + 40 * row)
            )
        

if len(datos['plots']) > 0:
    for i, data in enumerate(datos['plots']):
        plots[i].stage = data['stage']
        plots[i].timer = data['timer']
        plots[i].planted = data['planted']
        plots[i].full = data['full']
        

if len(datos['resboxes']) > 0:
    for i, data in enumerate(datos['resboxes']):
        resboxes[i].full = data['full']

for i in range(datos['seeds']):
    col = i // 6
    row = i % 6
    seeds.append(
        Plot(
            60 + col * 70,
            10 + row * 20)
        )
                






                                            #:)




a = sum(1 for box in resboxes if box.full)
selected = None
running = True
room = 'granja'
while running:
    dintext = font.render(f'dinero: {dinero}$', True, (0, 0, 0))
    seedtext = font.render(f'semillas: {len(seeds)}', True, (0, 0, 0))
    arboles = [a for a in plots if a.planted]
    hojas = [h for h in resboxes if h.full]
    plotext = font.render(f'arboles: {len(arboles)}', True, (0, 0, 0))
    hojatext = font.render(f'hojas: {len(hojas)} cajas', True, (0, 0, 0)) 
    buy1text = font2.render('comprar semillas', True, (0, 0, 0))
    
    for event in p.event.get():
        if event. type == p.QUIT:
            datos = {
        'seeds': len(seeds),
        'dinero': dinero,
        'plots': [
            {
                'stage': pl.stage,
                'timer': pl.timer,
                'planted': pl.planted,
                'full': pl.full
            }
            for pl in plots
        ],
        'resboxes': [
            {
                'full': rb.full
            }
            for rb in resboxes
        ]
        }
            guardar(datos)
            running = False
        if event. type == p.MOUSEBUTTONDOWN:
            detail = None
            detail2 = None
            detail3 = None
            for rb in resboxes:
                if rb.resplot.collidepoint(event.pos):
                    s2 = 'lleno' if rb.full else 'vacio'
                    detail3 = font.render(s2, True, (0, 0, 0))
            for pl in plots:
                if pl.field.collidepoint(event.pos):
                    s1 = 'plantada' if pl.planted else 'vacio'
                    detail = font.render(f'{s1}', True, (0, 0, 0))
                    detail2 = font.render(f'nivel: {pl.stage}', True, (0, 0, 0))
            if buy1.collidepoint(event.pos):
                if dinero >= precio1 and len(seeds) < 24:
                    dinero -= precio1
                    i = len(seeds)
                    col = i // 6
                    row = i % 6
                    seeds.append(Plot(60 + col * 70, 10 + row * 20))

            for seed in seeds:
                if seed.rect.collidepoint(event.pos):
                    selected = seed
                    seed.dragging = True

            if shears.collidepoint(event.pos):
                shdragg = True

        elif event. type == p.MOUSEMOTION:
            if selected and selected.dragging:
                selected.rect.center = event.pos
            if shdragg:
                shears.center = event.pos
                for plot in plots:
                    if plot.stage == 3:
                        if plot.field.colliderect(shears):
                            if a < 24:
                                plot.planted = False
                                plot.timer = 0
                                plot.stage = 0
                                resboxes[a].full = True
                                a += 1
                            
                            

        elif event. type == p.MOUSEBUTTONUP:
            if selected:
                for pl in plots:
                    if pl.field.colliderect(selected.rect):
                        pl.planted = True
                        try:
                            seeds.remove(selected)
                        except ValueError:
                            continue
                selected.dragging = False
                selected = None







            
        
                
            shdragg = False
            shears.x = 400
            shears.y = 10


                                                                                              #:)


    for pl in plots:
        if pl.planted:
            pl.timer += 1

            if pl.timer > 300:
                pl.stage = 1
            if pl.timer > 1000:
                pl.stage = 2
            if pl.timer > 2000:
                pl.stage = 3

                





    if room == 'habitacion':
        habitacion()

    if room == 'granja':
        
        screen.fill((190, 235, 190))
        p.draw.rect(screen, (220, 180, 140), yard)
        p.draw.rect(screen, (120, 60, 40), resbox)
        for res in resboxes:
            res.spawnres()
        for pl in plots:
            pl.spawn()
        
        for seed in seeds:
            seed.spawnseed()

        
        try:
            screen.blit(detail3, (380, 350))
        except NameError:
            pass
        except TypeError:
            pass
        try:
            screen.blit(detail, (380, 350))
            screen.blit(detail2, (380, 370))
        except NameError:
            pass
        except TypeError:
            pass
    
        p.draw.rect(screen, (120, 120, 80), buy1)
        p.draw.rect(screen, (150, 150, 150), shears)
        screen.blit(dintext, (780, 10))
        screen.blit(seedtext, (780, 30))
        screen.blit(plotext, (780, 50))
        screen.blit(hojatext, (780, 70))
        screen.blit(buy1text, (465, 17))
        screen.blit(img, (500, 330))
        screen.blit(llevarpng, (llevarect.x, llevarect.y))
        screen.blit(salapng, (salarect.x, salarect.y))
        screen.blit(tiendapng, (tiendarect.x, tiendarect.y))
        screen.blit(tallerpng, (tallerect.x, tallerect.y))
                                                                                #:)

    clock.tick(60)
    p.display.update()
