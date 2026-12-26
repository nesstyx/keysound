"""Звук клавиш как на планшете. Нажатия нигде не сохраняются и никуда не отправляются."""
import array
import math
import random

import pygame
from pynput import keyboard

VOLUME = 0.5   # громкость от 0.0 до 1.0
RATE = 44100


def make_click(freq, length=0.022):
    """Мягкий «ток»: короткий шум, пропущенный через резонатор на нужной частоте."""
    rnd = random.Random(7)   # одинаковый щелчок при каждом запуске
    r = math.exp(-1 / (RATE * 0.0016))
    k = 2 * r * math.cos(2 * math.pi * freq / RATE)
    y1 = y2 = 0.0
    raw = []
    for i in range(int(RATE * length)):
        t = i / RATE
        noise = rnd.uniform(-1, 1) * math.exp(-t / 0.0012)
        y = noise + k * y1 - r * r * y2
        y1, y2 = y, y1
        fade = min(1.0, t / 0.0006, (length - t) / 0.004)
        raw.append(y * fade)
    peak = max(abs(v) for v in raw)
    samples = array.array("h", (int(v / peak * 26000) for v in raw))
    sound = pygame.mixer.Sound(buffer=samples.tobytes())
    sound.set_volume(VOLUME)
    return sound


pygame.mixer.init(RATE, -16, 1, 256, allowedchanges=0)
pygame.mixer.set_num_channels(32)

# несколько вариантов, чтобы звук не надоедал
letters = [make_click(f) for f in (1750, 1800, 1850)]
space = make_click(1200, 0.028)
delete = make_click(1450)
modifier = make_click(1550)

pressed = set()


def key_code(key):
    if isinstance(key, keyboard.Key):
        return key.value.vk
    return key.vk


def on_press(key):
    code = key_code(key)
    if code in pressed:   # зажатая клавиша не строчит как пулемёт
        return
    pressed.add(code)

    if key in (keyboard.Key.space, keyboard.Key.enter):
        space.play()
    elif key in (keyboard.Key.backspace, keyboard.Key.delete):
        delete.play()
    elif isinstance(key, keyboard.Key):
        modifier.play()
    else:
        random.choice(letters).play()


def on_release(key):
    pressed.discard(key_code(key))


print("Звук клавиш включён. Чтобы выключить, закрой это окно.")
with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()