"""Sketch a story as a storyboard, in code (SKILL.md stage 1, draft.md "The sketch").

Copy nothing: import it from the project's own sketch script.

    import sys
    sys.path.insert(0, r"<this skill's folder>/scripts")
    from sketch_sheet import Board

    b = Board("short")                      # "short" = 9:16 panels, "long" = 16:9
    def p1(s):                              # s is a Sketch: its frame is 0..1 across, 0..1 down
        s.box(.55, .25, .95, .6, "microwave")
        s.person(.3, .9, .5, face="calm", label="man")
        s.thing(.38, .55, .08, "TUE")
        s.arrow(.42, .55, .6, .45, "puts it in")
    b.panel("0.0-2.6", "This is why you must never microwave a Tuesday.", p1,
            camera="push in", sound="door clunk")
    b.save("out/sketch/storyboard")         # -> storyboard-1.jpg, storyboard-2.jpg ... (6 panels a sheet)

Rough on purpose: grey pencil lines on paper, labels on everything. It shows what is in each frame,
where, what moves and what is said - not the look.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

PAPER, INK, SOFT, RED = (250, 248, 242), (40, 40, 46), (150, 150, 158), (200, 60, 50)


def _font(size, bold=False):
    for name in (("arialbd.ttf", "segoeuib.ttf") if bold else ("arial.ttf", "segoeui.ttf")):
        try:
            return ImageFont.truetype(name, size)      # Pillow looks in the system's font folders
        except OSError:
            pass
    return ImageFont.load_default()


class Sketch:
    """One panel's frame. All positions are fractions of the frame: x 0..1 left to right, y 0..1 top to bottom."""

    def __init__(self, draw, x0, y0, w, h):
        self.d, self.x0, self.y0, self.w, self.h = draw, x0, y0, w, h
        self.u = min(w, h)                     # sizes (radius, prop size) are fractions of the short side
        self.f = _font(max(15, self.u // 20))

    def _p(self, x, y):
        return (self.x0 + x * self.w, self.y0 + y * self.h)

    def label(self, x, y, text, color=INK):
        self.d.text(self._p(x, y), text, font=self.f, fill=color, anchor="mm")

    def line(self, pts, color=INK, width=3):
        self.d.line([self._p(x, y) for x, y in pts], fill=color, width=width, joint="curve")

    def box(self, x1, y1, x2, y2, label="", fill=None):
        self.d.rectangle([self._p(x1, y1), self._p(x2, y2)], outline=INK, width=3, fill=fill)
        if label:
            self.label((x1 + x2) / 2, (y1 + y2) / 2, label)

    def circle(self, x, y, r, label="", fill=None):
        cx, cy = self._p(x, y)
        rr = r * self.u
        self.d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=INK, width=3, fill=fill)
        if label:
            self.label(x, y, label)

    def thing(self, x, y, size, label):
        """A small labelled prop (a square)."""
        a, b = size * self.u / self.w, size * self.u / self.h
        self.box(x - a, y - b, x + a, y + b, label, fill=(232, 230, 224))

    def ground(self, y=.9):
        self.line([(0, y), (1, y)], SOFT, 2)

    def person(self, x, feet_y, height, face="calm", label="", arms=None):
        """A stick figure. arms: two (x, y) hand positions, e.g. to reach a prop."""
        r = height * .09                       # head radius, as a fraction of the frame's height
        k = self.h / self.w                    # so the figure keeps its shape in a wide or a tall frame
        head = feet_y - height + r
        hip = feet_y - height * .42
        sh = head + r * 1.5
        self.circle(x, head, r * self.h / self.u)
        self.line([(x, head + r), (x, hip)])
        leg, arm = height * .16 * k, height * .24 * k
        self.line([(x - leg, feet_y), (x, hip), (x + leg, feet_y)])
        hands = arms or [(x - arm, hip), (x + arm, hip)]
        self.line([hands[0], (x, sh), hands[1]])
        e, ex = r * .35, r * .35 * k
        mouth = {"calm": [(x - ex, head + e), (x + ex, head + e)],
                 "happy": [(x - ex, head + e * .7), (x, head + e * 1.4), (x + ex, head + e * .7)],
                 "sad": [(x - ex, head + e * 1.4), (x, head + e * .7), (x + ex, head + e * 1.4)],
                 "shock": [(x - ex * .4, head + e * .6), (x + ex * .4, head + e * .6), (x + ex * .4, head + e * 1.6),
                           (x - ex * .4, head + e * 1.6), (x - ex * .4, head + e * .6)]}.get(face, [])
        if mouth:
            self.line(mouth, width=2)
        if label:
            self.label(x, feet_y + .045, label, SOFT)

    def arrow(self, x1, y1, x2, y2, label="", color=RED):
        """Movement: what goes where in this beat."""
        self.line([(x1, y1), (x2, y2)], color, 4)
        (ax, ay), (bx, by) = self._p(x1, y1), self._p(x2, y2)
        t = math.atan2(by - ay, bx - ax)
        s = self.w * .035
        self.d.polygon([(bx, by), (bx - s * math.cos(t - .45), by - s * math.sin(t - .45)),
                        (bx - s * math.cos(t + .45), by - s * math.sin(t + .45))], fill=color)
        if label:
            self.label((x1 + x2) / 2, min(y1, y2) - .04, label, color)


class Board:
    def __init__(self, fmt="short", per_sheet=6):
        self.tall = fmt == "short"
        self.fw, self.fh = (360, 640) if self.tall else (640, 360)
        self.cols = 3 if self.tall else 2
        self.per_sheet = per_sheet
        self.panels = []

    def panel(self, time, line, draw, camera="", sound="", note=""):
        """time: "0.0-2.6" (seconds). line: the narration said over it ("" for a beat without a voice).
        draw: a function that takes a Sketch. camera / sound / note: one short phrase each."""
        self.panels.append((time, line, draw, camera, sound, note))

    def save(self, stem):
        os.makedirs(os.path.dirname(stem) or ".", exist_ok=True)
        pad, cap = 28, 190
        cw, ch = self.fw + pad, self.fh + cap + pad
        big, small, bold = _font(19), _font(16), _font(20, True)
        files = []
        for s in range(0, len(self.panels), self.per_sheet):
            chunk = self.panels[s:s + self.per_sheet]
            rows = math.ceil(len(chunk) / self.cols)
            img = Image.new("RGB", (self.cols * cw + pad, rows * ch + pad), (225, 222, 214))
            d = ImageDraw.Draw(img)
            for i, (time, line, draw, camera, sound, note) in enumerate(chunk):
                x = pad + (i % self.cols) * cw
                y = pad + (i // self.cols) * ch
                d.rectangle([x, y, x + self.fw, y + self.fh], fill=PAPER, outline=INK, width=2)
                draw(Sketch(d, x, y, self.fw, self.fh))
                ty = y + self.fh + 8
                d.text((x, ty), f"{s + i + 1}  ·  {time} s", font=bold, fill=INK)
                ty += 28
                said = f"“{line}”" if line else "(no voice)"
                for row in textwrap.wrap(said, self.fw // 10)[:4]:
                    d.text((x, ty), row, font=big, fill=INK)
                    ty += 24
                for tag, val in (("camera", camera), ("sound", sound), ("", note)):
                    if val:
                        for row in textwrap.wrap(f"{tag}: {val}" if tag else val, self.fw // 9)[:2]:
                            d.text((x, ty), row, font=small, fill=(95, 95, 104))
                            ty += 20
            path = f"{stem}-{s // self.per_sheet + 1}.jpg"
            img.save(path, quality=90)
            files.append(path)
        return files
