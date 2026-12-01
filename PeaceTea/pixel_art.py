# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
#  Team PeaceTea | IT-2107
#  Pixel Art - Sprite and Drawing Helpers
#
#  This file contains the pixel art designs, color palettes, and
#  drawing functions used for the game's characters and visuals.
#
#  Sprites use letters to represent colored pixels, while "." marks
#  transparent spaces.
# ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

import random

from settings import OUTLINE, YELLOW, ORANGE, GREY

MONSTER = [
    "...K........K...",
    "..KYK......KYK..",
    "..KYYK....KYYK..",
    "...KYKKKKKKYK...",
    "..KMMMMMMMMMMK..",
    ".KMLLMMMMMMMMMK.",
    ".KMLWWWMMWWWMMK.",
    ".KMMWKWMMWKWMMK.",
    ".KMMWWWMMWWWMMK.",
    ".KMMMMMMMMMMMMK.",
    ".KMMKWKWKWKWMMK.",
    ".KMMMKKKKKKMMMK.",
    ".KMMMMGGGGMMMMK.",
    ".KMMMGKMMKGMMMK.",
    ".KMMGGGGGGGGMMK.",
    ".KMMGGGKKGGGMMK.",
    ".KMMGGGGGGGGMMK.",
    "..KMMMMMMMMMMK..",
    "...KKKMKKMKKK...",
    "...KKK....KKK...",
]
MONSTER_COLORS = {"K": OUTLINE, "Y": YELLOW, "M": "#a24bff", "L": "#c995ff",
                "W": "#ffffff", "G": YELLOW}
MONSTER_KO_COLORS = {"K": OUTLINE, "Y": "#9a9ab0", "M": GREY, "L": "#8d8da3",
                    "W": "#d0d0e0", "G": "#9a9ab0"}

LOCK = [
    "...KKKKK...",
    "..KSSSSSK..",
    ".KSK...KSK.",
    ".KSK...KSK.",
    "KKKKKKKKKKK",
    "KGWGGGGGGGK",
    "KGGGGKGGGGK",
    "KGGGKKKGGGK",
    "KGGGGKGGGGK",
    "KGGGGKGGGGK",
    "KGGGGGGGGOK",
    "KKKKKKKKKKK",
]
LOCK_COLORS = {"K": OUTLINE, "S": "#c9c9e6", "G": YELLOW, "W": "#fff7c2", "O": ORANGE}

COIN = [
    ".KKKK.",
    "KGGGGK",
    "KGWGOK",
    "KGWGOK",
    "KGGOOK",
    ".KKKK.",
]
COIN_COLORS = {"K": OUTLINE, "G": YELLOW, "W": "#fff7c2", "O": ORANGE}

CLOUD = [
    "....WWWW......",
    "..WWWWWWWW.WW.",
    ".WWWWWWWWWWWWW",
    "WWWWWWWWWWWWWW",
    ".CCCCCCCCCCCC.",
]
CLOUD_COLORS = {"W": "#5b4a8f", "C": "#45366f"}

HERO = [
    "..KKKK..",
    ".KHHHHK.",
    "KHSSSSHK",
    "KSKSSKSK",
    "KSSSSSSK",
    ".KSSSSK.",
    "KCCCCCCK",
    "KCKCCKCK",
    ".KCCCCK.",
    ".KK..KK.",
]

# 5x5 pixel letters for the big titles
PIXEL_FONT = {
    "A": [".###.", "#...#", "#####", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "####.", "#....", "#####"],
    "F": ["#####", "#....", "####.", "#....", "#...."],
    "B": ["####.", "#...#", "####.", "#...#", "####."],
    "G": [".####", "#....", "#..##", "#...#", ".####"],
    "H": ["#...#", "#...#", "#####", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "#####"],
    "K": ["#...#", "#..#.", "###..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "####.", "#....", "#...."],
    "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
    "S": [".####", "#....", ".###.", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", ".###."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "V": ["#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#.."],
    "!": ["..#..", "..#..", "..#..", ".....", "..#.."],
    " ": [".....", ".....", ".....", ".....", "....."],
}


def draw_sprite(canvas, x, y, sprite, size, colors, tag=""):
    """Draws a sprite: every letter becomes a size x size square."""
    for row in range(len(sprite)):
        for col in range(len(sprite[row])):
            letter = sprite[row][col]
            if letter in colors:
                x1 = x + col * size
                y1 = y + row * size
                canvas.create_rectangle(x1, y1, x1 + size, y1 + size,
                                        fill=colors[letter], outline="", tags=tag)


def pixel_text_width(text, size):
    return len(text) * 6 * size - size


def draw_pixel_text(canvas, x, y, text, size, color, tag=""):
    """Draws big blocky text. First a dark shadow, then the color on top."""
    shadow = max(2, size // 2)
    for offset, fill in ((shadow, OUTLINE), (0, color)):
        for i in range(len(text)):
            pattern = PIXEL_FONT.get(text[i], PIXEL_FONT[" "])
            left = x + i * 6 * size
            for row in range(5):
                for col in range(5):
                    if pattern[row][col] == "#":
                        x1 = left + col * size + offset
                        y1 = y + row * size + offset
                        canvas.create_rectangle(x1, y1, x1 + size, y1 + size,
                                                fill=fill, outline="", tags=tag)


def draw_pixel_text_centered(canvas, center_x, y, text, size, color, tag=""):
    x = center_x - pixel_text_width(text, size) // 2
    draw_pixel_text(canvas, x, y, text, size, color, tag)


def draw_ground(canvas, width, top, height):
    """Grass and dirt tiles along the bottom of a canvas."""
    canvas.create_rectangle(0, top, width, top + height, fill="#6b3f2a", outline="")
    canvas.create_rectangle(0, top, width, top + 14, fill="#3ddc84", outline="")
    canvas.create_rectangle(0, top + 14, width, top + 18, fill="#1f9e5a", outline="")
    for x in range(0, width, 16):          # bumpy grass top
        if (x // 16) % 2 == 0:
            canvas.create_rectangle(x, top - 4, x + 8, top, fill="#3ddc84", outline="")
    for k in range(width // 12):          # little stones in the dirt
        sx = random.randint(0, width)
        sy = random.randint(top + 24, top + height - 6)
        canvas.create_rectangle(sx, sy, sx + 6, sy + 6, fill="#4e2d1e", outline="")
