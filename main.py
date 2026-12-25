#!/usr/bin/env python3
"""Caught Red-Pawed: a guilty dog beside a ruined Christmas dinner.

Offline, deterministic Pillow drawing. Writes /output/entry.png
(1024x1024). The scene is drawn at 2x and downscaled for smooth edges.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor; design space is 1024x1024
W = H = 1024

INK = (62, 34, 24)          # warm dark-brown outline
WALL_TOP = (38, 92, 84)
WALL_BOT = (24, 64, 60)
FLOOR = (146, 92, 54)
FLOOR_DARK = (116, 68, 38)
CREAM = (255, 246, 226)
RED = (196, 40, 44)
RED_DARK = (146, 24, 32)
GREEN = (36, 122, 62)
GREEN_DARK = (22, 88, 44)
GOLD = (244, 183, 49)
DOG = (222, 158, 82)
DOG_LIGHT = (246, 204, 140)
DOG_DARK = (176, 112, 52)
GRAVY = (122, 72, 34)
CRANBERRY = (168, 18, 46)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


class Pen:
    def __init__(self, draw):
        self.d = draw

    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=5):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=5):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def poly(self, coords, fill, outline=INK, width=5):
        self.d.polygon(pts(coords), fill=fill)
        if outline:
            self.d.line(pts(coords + [coords[0]]), fill=outline,
                        width=sc(width), joint="curve")

    def line(self, coords, fill=INK, width=6):
        self.d.line(pts(coords), fill=fill, width=sc(width), joint="curve")

    def arc(self, x0, y0, x1, y1, start, end, fill=INK, width=6):
        self.d.arc(box(x0, y0, x1, y1), start, end, fill=fill, width=sc(width))

    def rrect(self, x0, y0, x1, y1, radius, fill, outline=INK, width=5):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(radius),
                                 fill=fill, outline=outline,
                                 width=sc(width) if outline else 1)

    def blob(self, cx, cy, rx, ry, wobble, seed, fill, outline=None, width=4):
        coords = []
        for i in range(36):
            a = 2 * math.pi * i / 36
            w = (1.0 + wobble * math.sin(seed + 3 * a)
                 + 0.55 * wobble * math.sin(seed * 2.1 + 5 * a))
            coords.append((cx + rx * w * math.cos(a), cy + ry * w * math.sin(a)))
        self.poly(coords, fill, outline=outline, width=width)


def load_font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, sc(size))
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:
        return ImageFont.load_default()


def draw_room(p):
    # Wall with a soft vertical gradient, then floor boards.
    for y in range(0, 700, 8):
        t = y / 700
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        p.d.rectangle(box(0, y, W, y + 9), fill=col)
    p.d.rectangle(box(0, 690, W, H), fill=FLOOR)
    for i in range(-4, 12):
        p.line([(i * 130, 1024), (430 + i * 62, 692)], fill=FLOOR_DARK, width=4)
    for y in (742, 812, 900):
        p.line([(0, y), (W, y - 14)], fill=FLOOR_DARK, width=4)
    p.d.rectangle(box(0, 676, W, 696), fill=(18, 48, 44))
    # Rug under the crime scene.
    p.ellipse(70, 800, 970, 1006, (30, 96, 58), outline=(18, 64, 38), width=6)
    p.ellipse(130, 832, 910, 978, (40, 116, 68), outline=GOLD, width=4)
    # Window with snow, top right.
    p.rrect(742, 56, 968, 300, 14, (16, 42, 66), outline=(92, 58, 34), width=12)
    p.line([(855, 60), (855, 296)], fill=(92, 58, 34), width=9)
    p.line([(746, 178), (964, 178)], fill=(92, 58, 34), width=9)
    p.circle(905, 112, 27, (250, 240, 200), outline=None)
    for i in range(46):
        x = 758 + (i * 83) % 196
        y = 72 + (i * 47) % 214
        p.circle(x, y, 3 + (i % 3), (255, 255, 255), outline=None)
    # Garland and string lights across the top.
    for swag in range(3):
        x0 = -30 + swag * 360
        coords = [(x0 + i * 18, 26 + 58 * math.sin(math.pi * i / 20))
                  for i in range(21)]
        p.line(coords, fill=GREEN_DARK, width=13)
        p.line(coords, fill=GREEN, width=7)
        for i in range(1, 20, 2):
            x, y = coords[i]
            col = [RED, GOLD, (84, 190, 230), (255, 130, 170)][i % 4]
            p.circle(x, y + 16, 17, col, outline=None)
            p.circle(x, y + 16, 9, col, outline=INK, width=3)
            p.circle(x - 3, y + 12, 3, (255, 255, 255), outline=None)


def draw_tree(p):
    # Leaning Christmas tree at the left edge, star knocked crooked.
    p.poly([(96, 690), (132, 690), (124, 610), (104, 610)], (110, 66, 36))
    tiers = [(114, 210, 86), (114, 330, 118), (114, 470, 152), (114, 600, 182)]
    for cx, base, half in tiers:
        p.poly([(cx, base - 190), (cx - half, base), (cx - half // 2, base - 26),
                (cx, base + 6), (cx + half // 2, base - 26), (cx + half, base)],
               GREEN, width=5)
    for i in range(26):
        x = 34 + (i * 61) % 170
        y = 250 + (i * 53) % 400
        col = [RED, GOLD, (84, 190, 230), (255, 130, 170)][i % 4]
        p.circle(x, y, 10, col, width=3)
    # Crooked star.
    star = []
    for i in range(10):
        a = -math.pi / 2 + 0.42 + i * math.pi / 5
        r = 34 if i % 2 == 0 else 15
        star.append((122 + r * math.cos(a), 176 + r * math.sin(a)))
    p.poly(star, GOLD, width=4)
    # One bauble escaped onto the floor.
    p.circle(196, 716, 15, RED, width=4)
    p.circle(190, 710, 4, (255, 255, 255), outline=None)


def draw_table(p):
    # Legs first, then the dragged, crooked tablecloth.
    for x in (500, 918):
        p.poly([(x, 640), (x + 34, 640), (x + 42, 838), (x - 6, 838)],
               (104, 62, 34), width=5)
    # Hanging cloth, yanked down on the left where paws grabbed it.
    p.poly([(452, 512), (986, 470), (972, 700), (880, 664), (792, 706),
            (700, 668), (612, 716), (548, 800), (486, 716), (458, 640)],
           CREAM, width=6)
    # Red trim along the hem.
    p.line([(972, 688), (880, 652), (792, 694), (700, 656), (612, 704),
            (548, 788), (488, 704)], fill=RED, width=9)
    # Tabletop.
    p.poly([(438, 500), (700, 438), (992, 452), (986, 478), (452, 528)],
           (255, 252, 240), width=6)
    # Gravy lake and cranberry splats on the cloth.
    p.blob(700, 492, 150, 30, 0.16, 1.3, GRAVY)
    p.blob(880, 540, 66, 52, 0.22, 4.1, CRANBERRY)
    p.blob(584, 596, 30, 58, 0.14, 2.2, GRAVY)
    for x, y, r in ((812, 596, 12), (852, 626, 9), (618, 692, 10), (556, 560, 8)):
        p.circle(x, y, r, CRANBERRY, outline=None)
    # The turkey: mostly skeleton now, one drumstick left, ribs showing.
    p.ellipse(596, 414, 856, 512, (214, 224, 232), width=6)      # platter
    p.ellipse(624, 428, 828, 498, (188, 200, 212), outline=None)
    # Roast turkey with a huge bite taken out of its side.
    p.blob(720, 452, 98, 46, 0.06, 0.7, (198, 118, 54), outline=INK, width=5)
    p.blob(742, 436, 62, 26, 0.08, 2.4, (222, 150, 80), outline=None)
    # Pale meat exposed where the bite was taken, teeth arcs along it.
    p.blob(662, 454, 34, 36, 0.1, 1.8, (242, 222, 190), outline=INK, width=4)
    for bx, by in ((646, 432), (638, 456), (648, 478)):
        p.arc(bx - 16, by - 16, bx + 16, by + 16, 290, 110, width=5)
    # Surviving drumstick, bone sticking up.
    p.line([(796, 436), (858, 402)], fill=(250, 244, 224), width=15)
    p.circle(864, 398, 15, (250, 244, 224), width=4)
    p.circle(848, 386, 13, (250, 244, 224), width=4)
    p.blob(788, 448, 42, 32, 0.1, 3.0, (172, 92, 42), outline=INK, width=5)
    p.blob(776, 438, 20, 13, 0.1, 0.9, (206, 132, 70), outline=None)
    # Tipped gravy boat at the table edge, still pouring onto the cloth.
    p.poly([(606, 524), (648, 492), (700, 500), (716, 524), (676, 546),
            (628, 544)], (240, 244, 248), width=5)
    p.ellipse(640, 498, 700, 524, GRAVY, outline=INK, width=4)
    p.arc(692, 492, 736, 540, 300, 150, width=7)
    p.line([(622, 538), (614, 616)], fill=GRAVY, width=13)
    p.blob(612, 638, 36, 17, 0.14, 5.0, GRAVY)
    # Spilled wine glass on its side, red puddle spreading.
    p.poly([(900, 592), (934, 578), (928, 606)], (196, 226, 240), width=4)
    p.poly([(856, 604), (884, 592), (880, 618)], (214, 236, 248), width=4)
    p.blob(884, 632, 56, 16, 0.14, 1.9, (128, 20, 52))
    # Squashed Christmas pudding with a sprig of holly.
    p.blob(918, 512, 52, 26, 0.14, 2.8, (92, 52, 34), outline=INK, width=5)
    p.circle(918, 492, 10, RED, width=3)
    p.poly([(918, 492), (894, 472), (912, 466)], GREEN, width=3)
    p.poly([(918, 492), (942, 474), (928, 464)], GREEN, width=3)
    # Peas scattered in loose clusters, not a polka-dot pattern.
    for i in range(16):
        x = 560 + (i * 131) % 420 + (i % 3) * 14
        y = 486 + (i * 83) % 190
        p.circle(x, y, 8, (92, 176, 72), width=3)
    # Knocked-over chair, right side.
    p.poly([(880, 760), (1006, 700), (1022, 736), (896, 798)], (124, 76, 42), width=5)
    p.poly([(896, 798), (1022, 736), (1034, 770), (908, 834)], (104, 62, 34), width=5)
    for x0, y0, x1, y1 in ((906, 812, 886, 906), (1006, 762, 1030, 852)):
        p.line([(x0, y0), (x1, y1)], fill=(104, 62, 34), width=17)
        p.line([(x0, y0), (x1, y1)], fill=INK, width=3)


def paw_print(p, cx, cy, scale, colour):
    p.ellipse(cx - 17 * scale, cy - 8 * scale, cx + 17 * scale,
              cy + 16 * scale, colour, outline=None)
    for dx, dy in ((-22, -16), (-8, -24), (8, -24), (22, -16)):
        p.circle(cx + dx * scale, cy + dy * scale, 8 * scale, colour,
                 outline=None)


def draw_dog(p):
    # Tail curling out behind, wrapped in stolen tinsel.
    p.arc(452, 700, 640, 880, 300, 130, fill=DOG_DARK, width=44)
    p.arc(452, 700, 640, 880, 300, 130, fill=INK, width=4)
    for i in range(7):
        a = math.radians(320 + i * 24)
        x, y = 546 + 88 * math.cos(a), 790 + 84 * math.sin(a)
        p.circle(x, y, 9, [RED, GOLD, (84, 190, 230)][i % 3], width=3)
    # Sitting body: a round, very full pear.
    p.blob(362, 700, 168, 196, 0.03, 0.4, DOG, outline=INK, width=7)
    p.blob(362, 742, 104, 138, 0.03, 1.1, DOG_LIGHT, outline=None)
    # Haunches and back feet, toes splayed.
    for cx in (222, 502):
        p.blob(cx, 838, 84, 58, 0.05, cx, DOG, outline=INK, width=6)
        p.ellipse(cx - 58, 856, cx + 62, 914, DOG_LIGHT, width=6)
        for dx in (-34, -8, 20):
            p.line([(cx + dx, 866), (cx + dx, 896)], width=5)
    # Front legs: left paw raised in a "wasn't me" wave...
    p.poly([(286, 656), (334, 630), (196, 548), (152, 590)], DOG, width=6)
    p.circle(158, 562, 48, DOG_LIGHT, width=6)
    for dx, dy in ((-34, -30), (-10, -46), (18, -42), (38, -22)):
        p.circle(158 + dx, 562 + dy, 15, DOG_LIGHT, width=5)
    paw_print(p, 158, 570, 0.85, CRANBERRY)  # ...with cranberry on it
    # ...right paw still planted on the dragged tablecloth.
    p.poly([(420, 636), (466, 652), (548, 566), (508, 530)], DOG, width=6)
    p.circle(540, 548, 42, DOG_LIGHT, width=6)
    paw_print(p, 540, 554, 0.8, CRANBERRY)
    # Napkin bib, tucked in and thoroughly stained.
    p.poly([(282, 562), (442, 562), (428, 714), (362, 738), (296, 714)],
           CREAM, width=6)
    p.line([(296, 700), (362, 722), (428, 700)], fill=RED, width=7)
    p.blob(362, 646, 44, 50, 0.14, 2.6, GRAVY)
    p.blob(322, 600, 24, 19, 0.14, 4.4, CRANBERRY)
    p.circle(404, 686, 11, CRANBERRY, outline=None)
    # Tinsel garland worn like a scarf.
    for i in range(11):
        x = 262 + i * 20
        y = 556 + 26 * math.sin(math.pi * i / 10)
        p.circle(x, y, 12, [RED, GOLD, GREEN, (84, 190, 230)][i % 4], width=3)
    # Floppy ears, flattened back in surrender.
    p.blob(228, 452, 52, 118, 0.06, 1.7, DOG_DARK, outline=INK, width=6)
    p.blob(496, 452, 52, 118, 0.06, 3.9, DOG_DARK, outline=INK, width=6)
    # Big head, tilted.
    p.blob(362, 438, 152, 138, 0.02, 0.9, DOG, outline=INK, width=7)
    # Gravy-smeared muzzle.
    p.blob(362, 514, 96, 64, 0.04, 2.1, DOG_LIGHT, outline=INK, width=6)
    p.blob(282, 522, 24, 30, 0.14, 1.2, GRAVY)
    p.blob(444, 514, 20, 26, 0.14, 5.3, GRAVY)
    p.blob(398, 560, 22, 15, 0.14, 3.3, CRANBERRY)
    # Nose with a cranberry smear, one drip about to fall.
    p.ellipse(314, 458, 410, 518, (44, 30, 30), width=5)
    p.ellipse(332, 468, 372, 488, (255, 255, 255), outline=None)
    p.blob(396, 494, 19, 13, 0.14, 0.5, CRANBERRY)
    p.line([(362, 518), (362, 538)], width=6)
    p.circle(330, 588, 9, GRAVY, outline=None)
    # Awkward toothy grin.
    p.arc(288, 488, 436, 600, 18, 162, width=7)
    p.rrect(320, 542, 404, 576, 8, (255, 255, 255), width=5)
    for x in (348, 376):
        p.line([(x, 544), (x, 574)], width=4)
    # Huge shifty eyes, pupils slid hard toward the table.
    for cx in (292, 432):
        p.ellipse(cx - 46, 356, cx + 46, 452, (255, 255, 255), width=6)
        p.circle(cx + 26, 392, 19, (40, 26, 20), outline=None)
        p.circle(cx + 32, 384, 6, (255, 255, 255), outline=None)
    # Raised, pleading eyebrows.
    p.arc(240, 316, 344, 376, 205, 335, width=10)
    p.arc(380, 316, 484, 376, 205, 335, width=10)
    # Sweat drops of pure innocence.
    for x, y in ((176, 380), (552, 360), (566, 428)):
        p.poly([(x, y - 26), (x - 13, y + 12), (x + 13, y + 12)],
               (140, 214, 245), width=4)
        p.circle(x, y + 10, 13, (140, 214, 245), width=4)
    # Santa hat sliding over one ear, pom-pom dipped in gravy.
    p.poly([(268, 322), (330, 188), (452, 230), (486, 318)], RED, width=6)
    p.poly([(452, 230), (542, 294), (514, 348), (470, 294)], RED_DARK, width=6)
    p.rrect(252, 302, 500, 350, 24, CREAM, width=6)
    p.circle(524, 352, 34, CREAM, width=6)
    p.blob(524, 368, 26, 15, 0.14, 1.4, GRAVY)
    # Pleading brows redrawn over the brim so they read.
    p.arc(240, 322, 344, 382, 205, 335, width=10)
    p.arc(380, 322, 484, 382, 205, 335, width=10)
    # A crooked halo slipping off to one side, for good measure.
    p.d.ellipse(box(168, 238, 306, 284), outline=GOLD, width=sc(13))
    p.d.ellipse(box(168, 238, 306, 284), outline=INK, width=sc(3))


def draw_cat(p):
    # The unimpressed witness, pointing straight at the culprit.
    grey, dark = (128, 134, 146), (92, 98, 112)
    p.arc(806, 820, 934, 946, 320, 140, fill=dark, width=26)
    p.blob(812, 878, 62, 66, 0.04, 2.0, grey, outline=INK, width=6)
    p.poly([(748, 862), (772, 838), (690, 800), (668, 826)], grey, width=6)
    p.circle(676, 812, 20, (240, 242, 246), width=5)  # accusing paw
    p.circle(812, 788, 56, grey, width=6)
    p.poly([(772, 752), (762, 700), (800, 730)], grey, width=5)
    p.poly([(852, 752), (862, 700), (824, 730)], grey, width=5)
    p.poly([(776, 740), (772, 716), (792, 732)], (244, 170, 190), outline=None)
    p.poly([(848, 740), (852, 716), (832, 732)], (244, 170, 190), outline=None)
    for cx in (788, 836):  # narrowed, judgemental eyes
        p.ellipse(cx - 17, 776, cx + 17, 800, (255, 255, 255), width=4)
        p.circle(cx - 7, 788, 7, (40, 26, 20), outline=None)
        p.line([(cx - 20, 770), (cx + 20, 778)], width=7)
    p.poly([(804, 802), (820, 802), (812, 812)], (226, 110, 140), width=3)
    p.arc(790, 804, 834, 834, 20, 160, width=5)
    for dy in (-8, 2, 12):
        p.line([(760, 800 + dy), (716, 792 + dy)], width=4)
        p.line([(864, 800 + dy), (908, 792 + dy)], width=4)


def draw_evidence(p):
    # Red paw-print trail from the table straight to the dog.
    for x, y, s in ((640, 856, 1.0), (586, 884, 1.0), (640, 916, 0.95),
                    (576, 944, 0.9), (512, 922, 0.9)):
        paw_print(p, x, y, s, CRANBERRY)
    # Gravy puddle, broken plate, escaped drumstick bone.
    p.blob(612, 806, 86, 30, 0.18, 3.7, GRAVY)
    p.poly([(150, 934), (238, 918), (210, 962), (132, 966)], (240, 244, 248), width=5)
    p.poly([(252, 946), (316, 934), (296, 972), (238, 970)], (226, 234, 242), width=5)
    p.line([(420, 938), (500, 912)], fill=(250, 244, 224), width=17)
    p.circle(508, 908, 16, (250, 244, 224), width=4)
    p.circle(494, 892, 14, (250, 244, 224), width=4)
    p.blob(414, 942, 34, 24, 0.12, 1.6, (176, 96, 44), outline=INK, width=5)
    for i in range(18):
        x = 120 + (i * 113) % 800
        y = 852 + (i * 37) % 130
        p.circle(x, y, 8, (92, 176, 72), width=3)


def draw_caption(p):
    # The defence, in a speech bubble.
    p.poly([(560, 240), (492, 336), (624, 234)], (255, 255, 255), width=6)
    p.rrect(238, 78, 706, 252, 42, (255, 255, 255), width=7)
    font = load_font(47)
    lines = ("It was like this", "when I got here.")
    for i, text in enumerate(lines):
        w = p.d.textlength(text, font=font)
        p.d.text((sc(472) - w / 2, sc(104 + i * 62)), text,
                 font=font, fill=INK)


def render():
    img = Image.new("RGB", (sc(W), sc(H)), WALL_BOT)
    p = Pen(ImageDraw.Draw(img))
    draw_room(p)
    draw_tree(p)
    draw_table(p)
    draw_evidence(p)
    draw_dog(p)
    draw_cat(p)
    draw_caption(p)
    return img.resize((W, H), Image.LANCZOS)


def main():
    img = render()
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png", format="PNG", optimize=True)
    except OSError:
        try:
            img.save("entry.png", format="PNG", optimize=True)
        except OSError:
            pass


if __name__ == "__main__":
    main()
