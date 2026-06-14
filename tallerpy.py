import pygame

CAJA_W, CAJA_H = 140, 120

ORIGEN_X_CAJA_TALLER, ORIGEN_Y_CAJA_TALLER = 5, 500
ESPACIO_X_CAJA_TALLER, ESPACIO_Y_CAJA_TALLER = 135, 90
CAJAS_POR_FILA = 7
TOTAL_SLOTS_TALLER = 14


def posicion_caja_taller(indice):
    col = indice % CAJAS_POR_FILA
    fila = indice // CAJAS_POR_FILA
    x = ORIGEN_X_CAJA_TALLER + col * ESPACIO_X_CAJA_TALLER
    y = ORIGEN_Y_CAJA_TALLER + fila * ESPACIO_Y_CAJA_TALLER
    return x, y


SLOTS_CAJA_TALLER = [posicion_caja_taller(i) for i in range(TOTAL_SLOTS_TALLER)]


def slot_mas_cercano(x, y):
    """Devuelve el indice de slot mas cercano a (x, y)."""
    mejor_i = 0
    mejor_dist = None
    for i, (sx, sy) in enumerate(SLOTS_CAJA_TALLER):
        dist = (sx - x) ** 2 + (sy - y) ** 2
        if mejor_dist is None or dist < mejor_dist:
            mejor_dist = dist
            mejor_i = i
    return mejor_i


class Caja:
    def __init__(self, x, y, count, slot=0):
        self.x = x
        self.y = y
        self.count = count
        self.slot = slot
        self.rect = pygame.Rect(self.x, self.y, CAJA_W, CAJA_H)
        self.arrastrando = False

    def dibujar(self, superficie, recursos):
        if self.count > 5:
            superficie.blit(recursos.caja, (self.rect.x, self.rect.y))
        else:
            superficie.blit(recursos.caja1, (self.rect.x, self.rect.y))
