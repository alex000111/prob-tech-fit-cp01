"""Tico desenhado em um Canvas do Tkinter (widget da área de trabalho e balões).

É a mesma figura do painel (alba.js): um metrônomo com carinha. No foco o pêndulo balança
no ritmo; na distração ele sai do compasso; no cansaço fica parado; ao comemorar balança
com força. Os humores são happy, neutral, worried, tired e cheer.

O nome do módulo e da classe original (AlbaFigure) ficaram por histórico: o primeiro
mascote do app foi a Alba, uma bússola.

As coordenadas seguem o SVG do painel (viewBox 120 x 124, figura centrada em 60,64.5,
meia altura ~54) e são escaladas para o centro e o "raio" pedidos.
"""
from __future__ import annotations

import math
import time

BODY = '#2F8F83'
BODY_LIGHT = '#5CC4B5'
BODY_DARK = '#1F6E64'
BASE = '#185A52'
SLOT = '#164943'
ROD = '#FFF3E3'
WEIGHT = '#FF9B57'
FACE = '#FBF1E3'
INK = '#1A2625'
CHEEK = '#F7BFB0'
WHITE = '#FFFFFF'

MOODS = ('happy', 'neutral', 'worried', 'tired', 'cheer')

# Tic-tac do pêndulo por humor: (amplitude em graus, período em segundos)
SWING = {'happy': (14.0, 2.2), 'neutral': (8.0, 3.4), 'cheer': (26.0, 1.0)}
PIVOT_X, PIVOT_Y = 60.0, 76.0


class TicoFigure:
    """Desenha e anima o Tico. Chame animate() periodicamente (~16 a 25 vezes por segundo)."""

    def __init__(self, canvas, cx, cy, radius, tag='alba', extra_tags=()):
        self.c = canvas
        self.cx = float(cx)
        self.cy = float(cy)
        self.s = float(radius) / 52.0
        self.tag = tag
        self.tags = (tag,) + tuple(extra_tags)
        self.mood = 'happy'
        self.needle_target = 0.0
        self.needle = 0.0
        self.swing = 0.0
        self.bob = 0.0
        self._t0 = time.monotonic()
        self._next_blink = self._t0 + 3.0
        self._blink_until = 0.0
        self._hop_until = 0.0
        self._talk_until = 0.0
        self._talk_open = False
        self.animated = True
        self._draw()
        self._apply_mood()

    # ------------------------------------------------------------------
    def _p(self, x, y, dy=0.0):
        return self.cx + (x - 60.0) * self.s, self.cy + (y - 64.5) * self.s + dy

    def _pts(self, pts, dy=0.0):
        out = []
        for x, y in pts:
            out.extend(self._p(x, y, dy))
        return out

    def _oval(self, x, y, rx, ry, **kw):
        x1, y1 = self._p(x - rx, y - ry)
        x2, y2 = self._p(x + rx, y + ry)
        return self.c.create_oval(x1, y1, x2, y2, tags=self.tags, **kw)

    def _rounded(self, x1, y1, x2, y2, radius, color):
        """Retângulo de cantos redondos: polígono recuado com contorno grosso e junção redonda."""
        r = radius
        return self.c.create_polygon(
            *self._pts([(x1 + r, y1 + r), (x2 - r, y1 + r), (x2 - r, y2 - r), (x1 + r, y2 - r)]),
            fill=color, outline=color, width=max(1.0, 2 * r * self.s), joinstyle='round', tags=self.tags,
        )

    def _draw(self):
        c, s = self.c, self.s
        w = max(1.0, 2.2 * s)
        # Corpo do metrônomo (sem gradiente no Tk: base + faixa de brilho)
        c.create_polygon(*self._pts([(46, 22), (74, 22), (86, 112), (34, 112)]), fill=BODY, outline=BODY,
                         width=max(1.0, 8 * s), joinstyle='round', tags=self.tags)
        c.create_polygon(*self._pts([(46, 24), (52, 24), (42, 108), (36, 108)]), fill=BODY_LIGHT, outline='',
                         tags=self.tags)
        self._rounded(28, 110, 92, 119, 4, BASE)
        c.create_polygon(*self._pts([(55, 30), (65, 30), (67, 74), (53, 74)]), fill=SLOT, outline='', tags=self.tags)
        # Pêndulo (redesenhado a cada quadro)
        self.rod = c.create_line(0, 0, 0, 0, fill=ROD, width=max(1.0, 2.6 * s), capstyle='round', tags=self.tags)
        self.weight = c.create_polygon(0, 0, 0, 0, 0, 0, 0, 0, fill=WEIGHT, outline=WEIGHT,
                                       width=max(1.0, 1.5 * s), joinstyle='round', tags=self.tags)
        self.pivot = self._oval(PIVOT_X, PIVOT_Y, 3, 3, fill=ROD, outline='')
        # Rostinho
        self._rounded(39, 80, 81, 107, 8, FACE)
        self._oval(44.5, 97, 3, 1.8, fill=CHEEK, outline='')
        self._oval(75.5, 97, 3, 1.8, fill=CHEEK, outline='')
        self.eyes = [
            self._oval(51, 90, 3.2, 4, fill=INK, outline=''),
            self._oval(69, 90, 3.2, 4, fill=INK, outline=''),
            self._oval(52.2, 88.6, 1.1, 1.1, fill=WHITE, outline=''),
            self._oval(70.2, 88.6, 1.1, 1.1, fill=WHITE, outline=''),
        ]
        self.eyes_closed = [
            c.create_line(*self._pts([(47, 90), (51, 93), (55, 90)]), smooth=True, fill=INK, width=w, capstyle='round', tags=self.tags),
            c.create_line(*self._pts([(65, 90), (69, 93), (73, 90)]), smooth=True, fill=INK, width=w, capstyle='round', tags=self.tags),
        ]
        self.mouths = {
            'happy': c.create_line(*self._pts([(55, 97), (60, 102), (65, 97)]), smooth=True, fill=INK, width=w, capstyle='round', tags=self.tags),
            'neutral': c.create_line(*self._pts([(56, 99), (64, 99)]), fill=INK, width=w, capstyle='round', tags=self.tags),
            'worried': c.create_line(*self._pts([(55, 100.5), (60, 96.5), (65, 100.5)]), smooth=True, fill=INK, width=w, capstyle='round', tags=self.tags),
            'tired': c.create_line(*self._pts([(56, 99.5), (60, 98.5), (64, 99.5)]), smooth=True, fill=INK, width=w, capstyle='round', tags=self.tags),
            'cheer': c.create_polygon(*self._pts([(54, 96), (57, 101), (60, 102.5), (63, 101), (66, 96)]), smooth=True, fill=INK, outline='', tags=self.tags),
            'talk': self._oval(60, 99, 3.6, 3, fill=INK, outline=''),
        }
        # O pino e o rosto ficam por cima do pêndulo
        c.tag_raise(self.pivot)
        self._place_pendulum()

    # ------------------------------------------------------------------
    def _place_pendulum(self):
        offset = max(-40.0, min(40.0, self.needle))
        ang = math.radians(offset + self.swing)

        def rot(x, y):
            dx, dy = x - PIVOT_X, y - PIVOT_Y
            return (PIVOT_X + dx * math.cos(ang) - dy * math.sin(ang),
                    PIVOT_Y + dx * math.sin(ang) + dy * math.cos(ang))

        self.c.coords(self.rod, *self._pts([rot(60, 76), rot(60, 10)], self.bob))
        self.c.coords(self.weight, *self._pts([rot(55, 31), rot(65, 31), rot(65, 38), rot(55, 38)], self.bob))

    # Nome antigo, mantido para quem ainda chama
    _place_needle = _place_pendulum

    def _apply_mood(self):
        tired = self.mood == 'tired'
        blinking = time.monotonic() < self._blink_until
        for item in self.eyes:
            self.c.itemconfigure(item, state='hidden' if (tired or blinking) else 'normal')
        for item in self.eyes_closed:
            self.c.itemconfigure(item, state='normal' if (tired or blinking) else 'hidden')
        # Falando: alterna boca aberta / fechada
        shown = 'talk' if self._talk_open else self.mood
        for name, item in self.mouths.items():
            self.c.itemconfigure(item, state='normal' if name == shown else 'hidden')

    def set_state(self, mood=None, needle=None):
        if mood in MOODS and mood != self.mood:
            if mood == 'cheer' and self.mood != 'cheer':
                self._hop_until = time.monotonic() + 1.2
            self.mood = mood
            self._apply_mood()
        if needle is not None:
            self.needle_target = float(needle)

    def talk(self, seconds):
        """Mexe a boca por alguns segundos (enquanto o recado aparece)."""
        self._talk_until = max(self._talk_until, time.monotonic() + max(0.0, float(seconds)))

    def set_visible(self, visible):
        self.c.itemconfigure(self.tag, state='normal' if visible else 'hidden')
        if visible:
            self._apply_mood()

    def animate(self):
        """Um quadro: tic-tac do pêndulo, saída do compasso com mola, piscadas e pulinho ao comemorar."""
        now = time.monotonic()
        t = now - self._t0
        target = self.needle_target
        if self.mood == 'worried':
            target += 8.0 * math.sin(t * 4.0)
        self.needle += (target - self.needle) * 0.2

        swing = 0.0
        if self.animated and self.mood in SWING:
            amp, period = SWING[self.mood]
            swing = amp * math.sin(t * 2.0 * math.pi / period)
        self.swing += (swing - self.swing) * 0.35

        new_bob = 0.0
        if self.animated:
            new_bob = -1.6 * self.s * (0.5 - 0.5 * math.cos(t * 1.75))
            if now < self._hop_until:
                new_bob -= 9.0 * self.s * abs(math.sin((self._hop_until - now) * math.pi * 1.7))
        if abs(new_bob - self.bob) > 0.01:
            self.c.move(self.tag, 0, new_bob - self.bob)
            self.bob = new_bob

        if self.animated and now >= self._next_blink:
            self._blink_until = now + 0.16
            self._next_blink = now + 4.5 + (t * 7.3) % 2.5
            self._apply_mood()
        elif self._blink_until and now >= self._blink_until:
            self._blink_until = 0.0
            self._apply_mood()
        talk_open = now < self._talk_until and int(t * 7.5) % 2 == 0
        if talk_open != self._talk_open:
            self._talk_open = talk_open
            self._apply_mood()
        self._place_pendulum()


# Nome antigo (o primeiro mascote era a Alba); o widget ainda importa por ele
AlbaFigure = TicoFigure


def state_for(active, paused, category, idle_seconds, cheering=False):
    """Humor e deslocamento do pêndulo para o momento atual (mesma regra do painel)."""
    if cheering:
        return 'cheer', 0.0
    if not active:
        return 'neutral', 0.0
    if paused or float(idle_seconds or 0) >= 60:
        return 'tired', 0.0
    if category == 'distraction':
        return 'worried', -38.0
    if category in ('focus', 'study'):
        return 'happy', 0.0
    return 'neutral', 10.0
