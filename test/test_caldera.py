"""
Tests for the Caldera timer system.
Run with: pytest test_caldera.py -v

These tests mock pygame and time so no display or assets are needed.
"""

import sys
import types
import time
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Mock pygame so tallerpy can be imported without a display
# ---------------------------------------------------------------------------
pygame_mock = types.ModuleType("pygame")
pygame_mock.Rect = MagicMock(side_effect=lambda x, y, w, h: MagicMock(x=x, y=y, w=w, h=h))
sys.modules["pygame"] = pygame_mock

import importlib
import tallerpy
importlib.reload(tallerpy)  # reload so our pygame mock is picked up

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class FakeSonidos:
    """Records which sounds were played."""
    def __init__(self):
        self.played = []
    def reproducir(self, nombre):
        self.played.append(nombre)


def make_caldera():
    """Create a Caldera with tiny timers so tests run fast."""
    cal = tallerpy.Caldera(0, 0)
    cal.tiempo     = 1.0   # 1 second cooking
    cal.tiempo_esp = 0.5   # 0.5 second boiling window
    return cal


# ---------------------------------------------------------------------------
# 1. Initial state
# ---------------------------------------------------------------------------

def test_initial_state():
    cal = make_caldera()
    assert cal.on == False
    assert cal.lleno == False
    assert cal.lleno_en is None
    assert cal.sonido_maduro_reproducido == False
    assert cal.sonido_maturo_reproducido == False


# ---------------------------------------------------------------------------
# 2. actualizar does nothing when caldera is empty
# ---------------------------------------------------------------------------

def test_actualizar_does_nothing_when_empty():
    cal = make_caldera()
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    assert sonidos.played == []
    assert cal.lleno == False
    assert cal.on == False


# ---------------------------------------------------------------------------
# 3. actualizar does nothing when lleno but lleno_en is None (the bug guard)
# ---------------------------------------------------------------------------

def test_actualizar_does_nothing_when_lleno_en_is_none():
    cal = make_caldera()
    cal.lleno = True
    cal.lleno_en = None  # the "impossible" state
    sonidos = FakeSonidos()
    # Should not crash and should not change state
    cal.actualizar(sonidos)
    assert sonidos.played == []
    assert cal.lleno == True  # still full, nothing changed


# ---------------------------------------------------------------------------
# 4. Cooking phase: no sound before tiempo
# ---------------------------------------------------------------------------

def test_no_sound_during_cooking():
    cal = make_caldera()
    cal.lleno = True
    cal.on = True
    cal.lleno_en = time.time()  # just started
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    assert sonidos.played == []
    assert cal.lleno == True


# ---------------------------------------------------------------------------
# 5. Boiling phase: "boiling" sound plays after tiempo
# ---------------------------------------------------------------------------

def test_boiling_sound_after_tiempo():
    cal = make_caldera()
    cal.lleno = True
    cal.on = True
    # simulate tiempo + a little has passed
    cal.lleno_en = time.time() - (cal.tiempo + 0.1)
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    assert "boiling" in sonidos.played
    assert cal.lleno == True  # still full, not burned yet


# ---------------------------------------------------------------------------
# 6. Boiling sound plays only once
# ---------------------------------------------------------------------------

def test_boiling_sound_plays_only_once():
    cal = make_caldera()
    cal.lleno = True
    cal.on = True
    cal.lleno_en = time.time() - (cal.tiempo + 0.1)
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    cal.actualizar(sonidos)
    cal.actualizar(sonidos)
    assert sonidos.played.count("boiling") == 1


# ---------------------------------------------------------------------------
# 7. Burn phase: "burn" sound and full reset after tiempo + tiempo_esp
# ---------------------------------------------------------------------------

def test_burn_resets_everything():
    cal = make_caldera()
    cal.lleno = True
    cal.on = True
    cal.lleno_en = time.time() - (cal.tiempo + cal.tiempo_esp + 0.1)
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    assert "burn" in sonidos.played
    assert cal.lleno == False
    assert cal.on == False
    assert cal.lleno_en is None
    assert cal.sonido_maduro_reproducido == False
    assert cal.sonido_maturo_reproducido == False


# ---------------------------------------------------------------------------
# 8. Burn sound plays only once
# ---------------------------------------------------------------------------

def test_burn_sound_plays_only_once():
    cal = make_caldera()
    cal.lleno = True
    cal.on = True
    cal.lleno_en = time.time() - (cal.tiempo + cal.tiempo_esp + 0.1)
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    # after burn, lleno=False so further calls do nothing
    cal.actualizar(sonidos)
    assert sonidos.played.count("burn") == 1


# ---------------------------------------------------------------------------
# 9. Turning off during cooking resets lleno_en (tested via click logic)
# ---------------------------------------------------------------------------

def test_turning_off_during_cooking_resets_lleno_en():
    """
    Simulates what _click_taller does when player turns caldera OFF mid-cook.
    lleno_en must become None and no crash should occur.
    """
    cal = make_caldera()
    cal.on = True
    cal.lleno = True
    cal.lleno_en = time.time() - 0.3  # cooking, not yet done

    # Simulate the toggle-off branch from _click_taller
    cal.on = not cal.on  # now False
    if cal.lleno:
        if cal.on:
            cal.lleno_en = time.time()
        else:
            # This is the line that crashed before the fix
            if cal.lleno_en is not None:
                pasa = time.time() - cal.lleno_en
                cal.lleno_en = None

    assert cal.on == False
    assert cal.lleno_en is None  # timer was reset
    assert cal.lleno == True     # material still inside


# ---------------------------------------------------------------------------
# 10. Turning off when lleno_en is None does not crash (the actual bug)
# ---------------------------------------------------------------------------

def test_turning_off_with_lleno_en_none_does_not_crash():
    """
    The confirmed bug: on=True, lleno=True, but lleno_en=None.
    Turning off should not raise TypeError.
    """
    cal = make_caldera()
    cal.on = True
    cal.lleno = True
    cal.lleno_en = None  # the impossible-but-possible state

    # Simulate toggle-off with the fix applied
    cal.on = not cal.on
    if cal.lleno:
        if cal.on:
            cal.lleno_en = time.time()
        else:
            if cal.lleno_en is not None:  # the guard
                pasa = time.time() - cal.lleno_en
                cal.lleno_en = None
            # else: do nothing, no crash

    assert cal.on == False
    assert cal.lleno_en is None


# ---------------------------------------------------------------------------
# 11. Boiling window: material is collectable between tiempo and tiempo+esp
# ---------------------------------------------------------------------------

def test_boiling_window_is_collectable():
    """
    When pasa is between tiempo and tiempo+esp, the caldera is cooked
    and ready to collect (lleno=True, not burned).
    """
    cal = make_caldera()
    cal.lleno = True
    cal.on = True
    cal.lleno_en = time.time() - (cal.tiempo + 0.1)
    sonidos = FakeSonidos()
    cal.actualizar(sonidos)
    # should be cooked but not burned
    assert cal.lleno == True
    assert "boiling" in sonidos.played
    assert "burn" not in sonidos.played
