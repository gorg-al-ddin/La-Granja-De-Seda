import pygame
import json
import os

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCREEN_W, SCREEN_H = 950, 730
FPS = 30
SAVE_FILE = "guardado.json"

GROW_STAGE1 = 300
GROW_STAGE2 = 1000
GROW_MATURE = 2000

SEED_PRICE = 2
LEAF_SELL_PRICE = 1
WORM_PRICE = 20
MAX_SEEDS = 14
MAX_RESBOXES = 30
MAX_HOJAS = 27
MAX_WORMS = 20

PLOTS_COLS, PLOTS_ROWS = 4, 6
PLOT_ORIGIN_X, PLOT_ORIGIN_Y = 105, 165
PLOT_SPACING_X, PLOT_SPACING_Y = 71, 74

SEEDS_ORIGIN_X, SEEDS_ORIGIN_Y = 460, 205
SEEDS_SPACING_X, SEEDS_SPACING_Y = 45, 50

RESBOX_ORIGIN_X, RESBOX_ORIGIN_Y = 460, 370
RESBOX_SPACING_X, RESBOX_SPACING_Y = 50, 50

HOJAS_ORIGIN_X, HOJAS_ORIGIN_Y = 100, 160
HOJAS_SPACING_X, HOJAS_SPACING_Y = 40, 40
HOJAS_PER_COL = 9

WORM_ORIGIN_X, WORM_ORIGIN_Y = 440, 220
WORM_SPACING_X, WORM_SPACING_Y = 140, 150

SHEARS_HOME = (810, 60)


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def grid_position(index, origin_x, origin_y, spacing_x, spacing_y, per_col):
    col = index // per_col
    row = index % per_col
    return origin_x + col * spacing_x, origin_y + row * spacing_y


# ---------------------------------------------------------------------------
# Domain classes
# ---------------------------------------------------------------------------

class Plot:
    """A seed slot that can be planted, grown, and harvested."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.stage = 0
        self.timer = 0
        self.planted = False
        self.dragging = False
        self.rect = pygame.Rect(x, y, 25, 25)
        self.field = pygame.Rect(x, y, 55, 65)
        self.resplot = pygame.Rect(x, y, 40, 35)

    def update(self, sounds):
        if self.planted:
            self.timer += 1
            if self.timer > GROW_STAGE1:
                self.stage = 1
            if self.timer > GROW_STAGE2:
                self.stage = 2
            if self.timer == GROW_MATURE:
                sounds.play("mature")
            if self.timer > GROW_MATURE:
                self.stage = 3

    def draw(self, surface, assets):
        if self.stage == 0 and self.planted:
            surface.blit(assets.n0, (self.field.x, self.field.y))
        elif self.stage == 1:
            surface.blit(assets.n1, (self.x, self.y - 5))
        elif self.stage == 2:
            surface.blit(assets.n2, (self.x - 20, self.y - 20))
        elif self.stage == 3:
            surface.blit(assets.n3, (self.x - 28, self.y - 45))

    def draw_as_seed(self, surface, assets):
        surface.blit(assets.seed, (self.rect.x - 30, self.rect.y - 26))

    def draw_as_resbox(self, surface, assets):
        surface.blit(assets.leaf, (self.resplot.x - 10, self.resplot.y - 10))

    def to_dict(self):
        return {"stage": self.stage, "timer": self.timer, "planted": self.planted}


class HojaBox:
    """A collected leaf stored in the bedroom."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, 25, 25)

    def draw(self, surface, assets):
        surface.blit(assets.leaf, (self.x - 15, self.y - 15))


class Worm:

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.timer = 0
        self.age = 0
        self.hunger = 0
        self.health = 100
        self.stress = 0
        self.consumprate = 0
        self.starve = False
        self.ill = False
        self.live = True
        self.shell = pygame.Rect(self.x, self.y, 160, 110)
        
        



    
# ---------------------------------------------------------------------------
# Asset manager
# ---------------------------------------------------------------------------

class AssetManager:
    def __init__(self):
        def load_img(path, size=None, alpha=False):
            img = pygame.image.load(path).convert_alpha() if alpha else pygame.image.load(path)
            return pygame.transform.scale(img, size) if size else img

        w, h = 200, 140
        self.background = load_img("granja.png", (SCREEN_W, SCREEN_H))
        self.shop_bg = load_img("tienda.png", (SCREEN_W, SCREEN_H))
        self.bedroom_bg = load_img("habitacion.png", (SCREEN_W, SCREEN_H))
        self.config_bg = load_img("config.png", (600, 300), alpha=True)

        self.shears = load_img("shears.png", (80, 80), alpha=True)
        self.seed = load_img("semilla.png", (80, 75), alpha=True)
        self.n0 = load_img("nivel0.png", (57, 63))
        self.n1 = load_img("nivel1.png", (60, 60), alpha=True)
        self.n2 = load_img("nivel2.png", (100, 100), alpha=True)
        self.n3 = load_img("nivel3.png", (120, 120), alpha=True)
        self.leaf = load_img("hojas.png", (50, 50), alpha=True)

        self.sound_on = load_img("sonido on.png", (w, h), alpha=True)
        self.sound_off = load_img("sonido off.png", (w, h), alpha=True)
        self.music_on = load_img("musica on.png", (w, h), alpha=True)
        self.music_off = load_img("musica off.png", (w, h), alpha=True)


# ---------------------------------------------------------------------------
# Sound manager
# ---------------------------------------------------------------------------

class SoundManager:
    def __init__(self):
        pygame.mixer.music.load("morghesahar.mp3")
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(0.25)

        self._sounds = {
            "click": pygame.mixer.Sound("click.wav"),
            "plant": pygame.mixer.Sound("plant.wav"),
            "cut": pygame.mixer.Sound("cut.wav"),
            "mature": pygame.mixer.Sound("mature.wav"),
            "error": pygame.mixer.Sound("error.wav"),
            "sell": pygame.mixer.Sound("sell.wav"),
            "horn": pygame.mixer.Sound("horn.wav"),
        }
        self.sound_enabled = True
        self.music_enabled = True

    def play(self, name):
        if self.sound_enabled:
            self._sounds[name].play()

    def update_music(self):
        if self.music_enabled:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()


# ---------------------------------------------------------------------------
# Game state
# ---------------------------------------------------------------------------

class GameState:
    def __init__(self):
        self.money = 100
        self.plots: list[Plot] = []
        self.seeds: list[Plot] = []
        self.resboxes: list[Plot] = []
        self.hojas: list[HojaBox] = []
        self.worms: list[Worm] = []
        self.room = "farm"
        self.config_open = False
        self.shears_rect = pygame.Rect(*SHEARS_HOME, 80, 80)
        self.shears_dragging = False
        self.selected_seed: Plot | None = None
        self._seed_origin = (0, 0)

    # ------------------------------------------------------------------
    # Initialise collections from save data
    # ------------------------------------------------------------------

    def build_from_save(self, data: dict):
        self.money = data.get("dinero", 100)

        for col in range(PLOTS_COLS):
            for row in range(PLOTS_ROWS):
                self.plots.append(
                    Plot(
                        PLOT_ORIGIN_X + col * PLOT_SPACING_X,
                        PLOT_ORIGIN_Y + row * PLOT_SPACING_Y,
                    )
                )

        for i, pdata in enumerate(data.get("plots", [])):
            if i < len(self.plots):
                self.plots[i].stage = pdata["stage"]
                self.plots[i].timer = pdata["timer"]
                self.plots[i].planted = pdata["planted"]

        for i in range(data.get("seeds", 0)):
            x, y = grid_position(i, SEEDS_ORIGIN_X, SEEDS_ORIGIN_Y, SEEDS_SPACING_X, SEEDS_SPACING_Y, 2)
            self.seeds.append(Plot(x, y))

        for i in range(data.get("resboxes", 0)):
            x, y = grid_position(i, RESBOX_ORIGIN_X, RESBOX_ORIGIN_Y, RESBOX_SPACING_X, RESBOX_SPACING_Y, 5)
            self.resboxes.append(Plot(x, y))

        for i in range(data.get("hojascount", 0)):
            x, y = grid_position(i, HOJAS_ORIGIN_X, HOJAS_ORIGIN_Y, HOJAS_SPACING_X, HOJAS_SPACING_Y, HOJAS_PER_COL)
            self.hojas.append(HojaBox(x, y))

        for i in range(data.get("worms", 0)):
            x, y = grid_position(i, WORM_ORIGIN_X, WORM_ORIGIN_Y, WORM_SPACING_X, WORM_SPACING_Y, 4)
            self.worms.append(Worm(x, y))

    def to_dict(self) -> dict:
        return {
            "seeds": len(self.seeds),
            "resboxes": len(self.resboxes),
            "hojascount": len(self.hojas),
            "worms": len(self.worms),
            "dinero": self.money,
            "sonido": True,
            "musica": True,
            "plots": [p.to_dict() for p in self.plots],
        }

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def add_resbox(self):
        i = len(self.resboxes)
        x, y = grid_position(i, RESBOX_ORIGIN_X, RESBOX_ORIGIN_Y, RESBOX_SPACING_X, RESBOX_SPACING_Y, 5)
        self.resboxes.append(Plot(x, y))

    def add_seed(self):
        i = len(self.seeds)
        x, y = grid_position(i, SEEDS_ORIGIN_X, SEEDS_ORIGIN_Y, SEEDS_SPACING_X, SEEDS_SPACING_Y, 2)
        self.seeds.append(Plot(x, y))
        
    def add_worm(self):
        i = len(self.worms)
        x, y = grid_position(i, WORM_ORIGIN_X, WORM_ORIGIN_Y, WORM_SPACING_X, WORM_SPACING_Y, 4)
        self.worms.append(Worm(x, y))
    
    def add_hoja(self):
        i = len(self.hojas)
        x, y = grid_position(i, HOJAS_ORIGIN_X, HOJAS_ORIGIN_Y, HOJAS_SPACING_X, HOJAS_SPACING_Y, HOJAS_PER_COL)
        self.hojas.append(HojaBox(x, y))

    def deliver_leaves(self, sounds):
        cost = 20 + len(self.resboxes)
        can_fit = (len(self.hojas) + len(self.resboxes)) <= MAX_HOJAS
        if not self.resboxes:
            sounds.play("error")
            return
        if not can_fit or self.money < cost:
            sounds.play("error")
            return
    
        self.money -= cost
        sounds.play("horn")
        for _ in range(len(self.resboxes)):
            self.add_hoja()
        self.resboxes.clear()

    def buy_seed(self, sounds):
        if self.money >= SEED_PRICE and len(self.seeds) < MAX_SEEDS:
            self.money -= SEED_PRICE
            self.add_seed()
            sounds.play("sell")
        else:
            sounds.play("error")

    def sell_leaf(self, sounds):
        if self.resboxes:
            self.money += LEAF_SELL_PRICE
            self.resboxes.pop()
            sounds.play("sell")
        else:
            sounds.play("error")

    def buy_worm(self, sounds):
        if self.money >= WORM_PRICE and len(self.worms) < MAX_WORMS:
            self.money -= WORM_PRICE
            self.add_worm()
            sounds.play("sell")
        else:
            sounds.play("error")


# ---------------------------------------------------------------------------
# Save / load
# ---------------------------------------------------------------------------

def save_game(state: GameState, sounds: SoundManager):
    data = state.to_dict()
    data["sonido"] = sounds.sound_enabled
    data["musica"] = sounds.music_enabled
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def load_game() -> dict:
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"seeds": 14, "plots": [], "resboxes": 0, "dinero": 100, "hojascount": 0, "sonido": True, "musica": True}


# ---------------------------------------------------------------------------
# Rects (UI regions that don't move)
# ---------------------------------------------------------------------------

bedroom_door_rect = pygame.Rect(825, 355, 77, 70)
shop_door_rect = pygame.Rect(825, 439, 77, 70)
truck_rect = pygame.Rect(820, 165, 85, 60)
config_btn_rect = pygame.Rect(705, 53, 40, 40)
sound_toggle_rect = pygame.Rect(430, 190, 100, 30)
music_toggle_rect = pygame.Rect(sound_toggle_rect.x, sound_toggle_rect.y + 70, sound_toggle_rect.width, sound_toggle_rect.height)
back_btn_rect = pygame.Rect(645, 338, 90, 30)

# Shop rects
shop_exit_rect = pygame.Rect(860, 170, 90, 390)
shop_seed_rect = pygame.Rect(380, 250, 150, 110)
shop_leaf_rect = pygame.Rect(185, 50, 165, 135)
shop_worm_rect = pygame.Rect(95, 345, 175, 70)
# Bedroom rects
bedroom_exit_rect = pygame.Rect(20, 30, 230, 70)


# ---------------------------------------------------------------------------
# Renderer
# ---------------------------------------------------------------------------

class Renderer:
    def __init__(self, surface: pygame.Surface, assets: AssetManager):
        self.surface = surface
        self.assets = assets
        self.font = pygame.font.Font(None, 26)

    def _text(self, text, color=(200, 200, 0)):
        return self.font.render(text, True, color)

    def draw_farm(self, state: GameState):
        s = self.surface
        a = self.assets
        s.blit(a.background, (0, 0))
        s.blit(self._text(f"{state.money}$"), (250, 65))
        s.blit(self._text(f"{len(state.seeds)}"), (590, 65))
        s.blit(self._text(f"{len(state.resboxes)} cajas"), (420, 65))

        for plot in state.plots:
            plot.draw(s, a)
        for rb in state.resboxes:
            rb.draw_as_resbox(s, a)
        for seed in state.seeds:
            seed.draw_as_seed(s, a)

        s.blit(a.shears, (state.shears_rect.x, state.shears_rect.y))

    def draw_shop(self, state: GameState):
        s = self.surface
        s.blit(self.assets.shop_bg, (0, 0))
        s.blit(self._text(f"{state.money}$"), (840, 40))
        s.blit(self._text(f"{len(state.seeds)}"), (200, 675))
        s.blit(self._text(f"{len(state.resboxes)} cajas"), (357, 675))

    def draw_bedroom(self, state: GameState):
        s = self.surface
        a = self.assets
        s.blit(a.bedroom_bg, (0, 0))
        s.blit(self._text(f"{state.money}$"), (440, 62))
        s.blit(self._text(f"{len(state.hojas)} hojas"), (570, 60))
        for h in state.hojas:
            h.draw(s, a)
        for w in state.worms:
            w.draw(s, a)

    def draw_config(self, sounds: SoundManager):
        s = self.surface
        a = self.assets
        d, dd = 15, 43
        s.blit(a.config_bg, (200, 100))
        s.blit(a.sound_on if sounds.sound_enabled else a.sound_off, (sound_toggle_rect.x - d, sound_toggle_rect.y - dd))
        s.blit(a.music_on if sounds.music_enabled else a.music_off, (music_toggle_rect.x - d, music_toggle_rect.y - dd))


# ---------------------------------------------------------------------------
# Input handler
# ---------------------------------------------------------------------------

class InputHandler:
    def handle_mousedown(self, pos, state: GameState, sounds: SoundManager):
        if state.room == "bedroom":
            self._bedroom_down(pos, state, sounds)
        elif state.room == "shop":
            self._shop_down(pos, state, sounds)
        elif state.config_open:
            self._config_down(pos, state, sounds)
        else:
            self._farm_down(pos, state, sounds)

    def _bedroom_down(self, pos, state: GameState, sounds: SoundManager):
        if bedroom_exit_rect.collidepoint(pos):
            state.room = "farm"
            sounds.play("click")

    def _shop_down(self, pos, state: GameState, sounds: SoundManager):
        if shop_exit_rect.collidepoint(pos):
            state.room = "farm"
            sounds.play("click")
        elif shop_leaf_rect.collidepoint(pos):
            state.sell_leaf(sounds)
        elif shop_seed_rect.collidepoint(pos):
            state.buy_seed(sounds)
        elif shop_worm_rect.collidepoint(pos):
            state.buy_worm(sounds)

    def _config_down(self, pos, state: GameState, sounds: SoundManager):
        if sound_toggle_rect.collidepoint(pos):
            sounds.sound_enabled = not sounds.sound_enabled
            sounds.play("click")
        elif music_toggle_rect.collidepoint(pos):
            sounds.play("click")
            sounds.music_enabled = not sounds.music_enabled
        elif back_btn_rect.collidepoint(pos):
            state.config_open = False
            sounds.play("click")

    def _farm_down(self, pos, state: GameState, sounds: SoundManager):
        if bedroom_door_rect.collidepoint(pos):
            state.room = "bedroom"
            sounds.play("click")
        elif shop_door_rect.collidepoint(pos):
            state.room = "shop"
            sounds.play("click")
        elif truck_rect.collidepoint(pos):
            state.deliver_leaves(sounds)
        elif config_btn_rect.collidepoint(pos):
            state.config_open = True
            sounds.play("click")
        else:
            for seed in state.seeds:
                if seed.rect.collidepoint(pos):
                    state.selected_seed = seed
                    seed.dragging = True
                    state._seed_origin = (seed.rect.x, seed.rect.y)
                    break
            if state.shears_rect.collidepoint(pos):
                state.shears_dragging = True

    def handle_mousemotion(self, pos, state: GameState, sounds: SoundManager):
        if state.room != "farm" or state.config_open:
            return

        if state.selected_seed and state.selected_seed.dragging:
            state.selected_seed.rect.center = pos

        if state.shears_dragging:
            state.shears_rect.center = pos
            self._try_shear(state, sounds)

    def _try_shear(self, state: GameState, sounds: SoundManager):
        for plot in state.plots:
            if plot.stage == 3 and plot.field.colliderect(state.shears_rect):
                if len(state.resboxes) < MAX_RESBOXES:
                    plot.planted = False
                    plot.timer = 0
                    plot.stage = 0
                    state.add_resbox()
                    sounds.play("cut")

    def handle_mouseup(self, state: GameState, sounds: SoundManager):
        if state.room != "farm" or state.config_open:
            return

        if state.selected_seed:
            placed = False
            for plot in state.plots:
                if plot.field.colliderect(state.selected_seed.rect) and not plot.planted:
                    plot.planted = True
                    sounds.play("plant")
                    state.seeds.remove(state.selected_seed)
                    placed = True
                    break

            if not placed:
                state.selected_seed.rect.x, state.selected_seed.rect.y = state._seed_origin

            state.selected_seed.dragging = False
            state.selected_seed = None

        state.shears_dragging = False
        state.shears_rect.x, state.shears_rect.y = SHEARS_HOME


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    pygame.init()
    pygame.font.init()
    pygame.mixer.init()

    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("La Granja De Seda")
    clock = pygame.time.Clock()

    assets = AssetManager()
    sounds = SoundManager()

    save_data = load_game()
    sounds.sound_enabled = save_data.get("sonido", True)
    sounds.music_enabled = save_data.get("musica", True)

    state = GameState()
    state.build_from_save(save_data)

    renderer = Renderer(screen, assets)
    input_handler = InputHandler()

    running = True
    while running:
        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_game(state, sounds)
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                print(event.pos)
                input_handler.handle_mousedown(event.pos, state, sounds)

            elif event.type == pygame.MOUSEMOTION:
                input_handler.handle_mousemotion(event.pos, state, sounds)

            elif event.type == pygame.MOUSEBUTTONUP:
                input_handler.handle_mouseup(state, sounds)

        # --- Update ---
        for plot in state.plots:
            plot.update(sounds)

        sounds.update_music()

        # --- Draw ---
        if state.room == "shop":
            renderer.draw_shop(state)
        elif state.room == "bedroom":
            renderer.draw_bedroom(state)
        else:
            renderer.draw_farm(state)

        if state.config_open:
            renderer.draw_config(sounds)

        clock.tick(FPS)
        pygame.display.update()


if __name__ == "__main__":
    main()
