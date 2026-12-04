"""384px black-and-white puzzle page drawn with Pillow. Three styles: newspaper, minimal, pixel."""

import datetime as dt
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .sudoku import BOX_C, BOX_R, N

W = 384
FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"

# explicit lists instead of strftime("%B"), which depends on the system locale
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

BLACK, WHITE = 0, 255


def _font(file, size, weight=None):
    f = ImageFont.truetype(str(FONT_DIR / file), size)
    if weight is not None:
        f.set_variation_by_axes([weight])
    return f


def long_date(d):
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


# --- drawing helpers --------------------------------------------------------

def text_center(draw, cx, cy, s, font):
    """Centers the visual bounding box of the text on (cx, cy)."""
    b = draw.textbbox((0, 0), s, font=font)
    draw.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), s, font=font, fill=BLACK)


def text_at(draw, x, y, s, font, align="left"):
    """y = top edge of the text. Returns the bottom edge."""
    b = draw.textbbox((0, 0), s, font=font)
    w = b[2] - b[0]
    if align == "center":
        x = x - w / 2
    elif align == "right":
        x = x - w
    draw.text((x - b[0], y - b[1]), s, font=font, fill=BLACK)
    return y + (b[3] - b[1])


def wrap(draw, s, font, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def paragraph(draw, x, y, s, font, max_w, line_h, align="left"):
    for line in wrap(draw, s, font, max_w):
        cx = x + max_w / 2 if align == "center" else x
        text_at(draw, cx, y, line, font, align)
        y += line_h
    return y


def hline(draw, x0, x1, y, w):
    draw.rectangle([x0, y, x1 - 1, y + w - 1], fill=BLACK)
    return y + w


def dashed_hline(draw, x0, x1, y, w, on=4, off=4):
    x = x0
    while x < x1:
        draw.rectangle([x, y, min(x + on, x1) - 1, y + w - 1], fill=BLACK)
        x += on + off


def dashed_vline(draw, x, y0, y1, w, on=4, off=4):
    y = y0
    while y < y1:
        draw.rectangle([x, y, x + w - 1, min(y + on, y1) - 1], fill=BLACK)
        y += on + off


def sudoku_grid(draw, x0, y0, cell, grid, font, thin, thick, dotted=False, digit=None):
    """Draws the grid; (x0, y0) is the top-left of the outer frame. Returns the bottom edge."""
    size = cell * N
    # cell contents
    for i, v in enumerate(grid):
        if v:
            r, c = divmod(i, N)
            cx = x0 + thick / 2 + c * cell + cell / 2
            cy = y0 + thick / 2 + r * cell + cell / 2
            if digit:
                digit(draw, cx, cy, v)
            else:
                text_center(draw, cx, cy, str(v), font)
    # lines: each line is centered on its own position
    for i in range(N + 1):
        pos = round(thick / 2 + i * cell)
        v_thick = i % BOX_C == 0
        h_thick = i % BOX_R == 0
        wv = thick if v_thick else thin
        wh = thick if h_thick else thin
        x = x0 + pos - wv // 2
        y = y0 + pos - wh // 2
        if dotted and not v_thick:
            dashed_vline(draw, x, y0, y0 + size + thick, wv)
        else:
            draw.rectangle([x, y0, x + wv - 1, y0 + size + thick - 1], fill=BLACK)
        if dotted and not h_thick:
            dashed_hline(draw, x0, x0 + size + thick, y, wh)
        else:
            draw.rectangle([x0, y, x0 + size + thick - 1, y + wh - 1], fill=BLACK)
    return y0 + size + thick


def bitmap(draw, x, y, rows, scale):
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "1":
                draw.rectangle([x + c * scale, y + r * scale,
                                x + (c + 1) * scale - 1, y + (r + 1) * scale - 1], fill=BLACK)


HEART = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000"]
STAR = ["0001000", "0011100", "1111111", "0111110", "0011100", "0110110", "1100011"]

# 5x7 bitmap digits for the pixel style (in Pixelify, 5 looks like S)
DIGITS = {
    1: ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    2: ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    3: ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    4: ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    5: ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    6: ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
}


def bitmap_digit(scale):
    def draw_digit(draw, cx, cy, v):
        bitmap(draw, round(cx - 2.5 * scale), round(cy - 3.5 * scale), DIGITS[v], scale)
    return draw_digit


GLYPHS = {
    **{str(k): v for k, v in DIGITS.items()},
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["0", "0", "0", "0", "0", "0", "1"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "<": ["00001", "00010", "00100", "01000", "00100", "00010", "00001"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "-": ["000", "000", "000", "111", "000", "000", "000"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
}


def bitmap_text(draw, x, y, s, scale, align="left"):
    """Bitmap glyph string. y = top edge of the 7-row body. Returns the bottom edge."""
    width = sum((len(GLYPHS[ch][0]) + 1) * scale for ch in s) - scale
    if align == "center":
        x -= width / 2
    elif align == "right":
        x -= width
    x = round(x)
    for ch in s:
        rows = GLYPHS[ch]
        bitmap(draw, x, y - (len(rows) - 7) * scale, rows, scale)
        x += (len(GLYPHS[ch][0]) + 1) * scale
    return y + 7 * scale


# --- styles -----------------------------------------------------------------

INSTR = "Place the digits 1 to 6 exactly once in every row, every column and every bold 2x3 box."


def _newspaper(draw, date, puzzle, yesterday):
    M = 12
    head = _font("OldStandard-Bold.ttf", 46)
    reg = _font("OldStandard-Regular.ttf", 18)
    bold18 = _font("OldStandard-Bold.ttf", 18)
    sect = _font("OldStandard-Bold.ttf", 26)
    small = _font("OldStandard-Regular.ttf", 16)
    num = _font("OldStandard-Bold.ttf", 38)
    num_s = _font("OldStandard-Bold.ttf", 15)

    y = 10
    y = hline(draw, M, W - M, y, 2) + 10
    y = text_at(draw, W / 2, y, "Daily Puzzle", head, "center") + 12
    y = hline(draw, M, W - M, y, 4) + 3
    y = hline(draw, M, W - M, y, 2) + 8
    text_at(draw, M, y, long_date(date), reg)
    y = text_at(draw, W - M, y, WEEKDAYS[date.weekday()], reg, "right") + 8
    y = hline(draw, M, W - M, y, 2) + 18

    y = text_at(draw, W / 2, y, "MINI SUDOKU", sect, "center") + 8
    y = text_at(draw, W / 2, y, "Difficulty: Standard", small, "center") + 12
    y = paragraph(draw, M + 8, y, INSTR, small, W - 2 * M - 16, 21, "center") + 10

    cell = 56
    gx = (W - (cell * N + 4)) // 2
    y = sudoku_grid(draw, gx, y, cell, puzzle, num, thin=2, thick=4) + 20

    y = hline(draw, M, W - M, y, 2) + 12
    sc = 20
    sy = y
    y_end = sudoku_grid(draw, M, sy, sc, yesterday[1], num_s, thin=1, thick=3)
    tx = M + sc * N + 3 + 16
    ty = text_at(draw, tx, sy + 10, "Yesterday's Solution", bold18) + 6
    text_at(draw, tx, ty, long_date(yesterday[0]), small)
    y = y_end + 14
    y = hline(draw, M, W - M, y, 4) + 8
    y = text_at(draw, W / 2, y, "bozima.log", small, "center")
    return y + 10


def _minimal(draw, date, puzzle, yesterday):
    M = 18
    big = _font("SpaceGrotesk[wght].ttf", 76, 700)
    mid = _font("SpaceGrotesk[wght].ttf", 20, 500)
    reg = _font("SpaceGrotesk[wght].ttf", 16, 400)
    lab = _font("SpaceGrotesk[wght].ttf", 15, 600)
    num = _font("SpaceGrotesk[wght].ttf", 34, 600)
    sol = _font("SpaceGrotesk[wght].ttf", 17, 500)

    y = 22
    day = f"{date.day:02d}"
    b = draw.textbbox((0, 0), day, font=big)
    top = y
    y_big = text_at(draw, M, y, day, big)
    tx = M + (b[2] - b[0]) + 14
    text_at(draw, tx, top + 10, MONTHS[date.month - 1] + f" {date.year}", mid)
    text_at(draw, tx, top + 40, WEEKDAYS[date.weekday()].lower(), mid)
    # on the weekday line: month names like "September 2026" are too long to share a line
    text_at(draw, W - M, top + 44, "mini sudoku", reg, "right")
    y = y_big + 30

    cell = 57
    gx = (W - (cell * N + 4)) // 2
    y = sudoku_grid(draw, gx, y, cell, puzzle, num, thin=2, thick=4) + 24
    y = paragraph(draw, gx, y, "Write 1–6 once in every row, column and box.",
                  reg, cell * N, 21) + 28

    y = text_at(draw, M, y, "yesterday's solution", lab) + 12
    sol_digits = yesterday[1]
    for r in range(N):
        row = sol_digits[r * N:(r + 1) * N]
        s = "  ".join(str(d) for d in row[:BOX_C]) + "     " + "  ".join(str(d) for d in row[BOX_C:])
        y = text_at(draw, M, y, s, sol) + (14 if r % BOX_R == BOX_R - 1 else 7)
    y += 12
    y = hline(draw, M, W - M, y, 2) + 10
    text_at(draw, M, y, "bozima.log", reg)
    y = text_at(draw, W - M, y, date.isoformat(), reg, "right")
    return y + 14


def _pixel(draw, date, puzzle, yesterday):
    M = 10
    sub = _font("PixelifySans[wght].ttf", 18, 500)
    lab = _font("PixelifySans[wght].ttf", 22, 600)
    reg = _font("PixelifySans[wght].ttf", 16, 400)
    draw.fontmode = "1"  # pixel font: no antialiasing

    # title box (dashed frame)
    y = 10
    box_top = y
    y += 16
    y = bitmap_text(draw, W / 2, y + 6, "DAILY PUZZLE", 3, "center") + 12
    y = bitmap_text(draw, W / 2, y, f">> {date.isoformat()} <<", 2, "center") + 14
    box_bot = y
    dashed_hline(draw, M, W - M, box_top, 3, 6, 4)
    dashed_hline(draw, M, W - M, box_bot, 3, 6, 4)
    dashed_vline(draw, M, box_top, box_bot + 3, 3, 6, 4)
    dashed_vline(draw, W - M - 3, box_top, box_bot + 3, 3, 6, 4)
    bitmap(draw, M + 12, box_top + 22, STAR, 3)
    bitmap(draw, W - M - 12 - 21, box_top + 22, STAR, 3)
    y += 14

    # checkerboard strip
    sq = 8
    for r in range(2):
        for c in range(W // sq):
            if (r + c) % 2 == 0:
                draw.rectangle([c * sq, y + r * sq, (c + 1) * sq - 1, y + (r + 1) * sq - 1], fill=BLACK)
    y += 2 * sq + 16

    text_at(draw, M, y, "[ MINI SUDOKU ]", lab)
    y = text_at(draw, W - M, y + 4, f"{WEEKDAYS[date.weekday()].lower()} / standard", reg, "right") + 16

    cell = 56
    gx = (W - (cell * N + 4)) // 2
    y = sudoku_grid(draw, gx, y, cell, puzzle, None, thin=2, thick=4, dotted=True,
                    digit=bitmap_digit(5)) + 14
    y = paragraph(draw, gx, y, "> every row / col / box: 1-6, no repeats_", reg, cell * N, 20) + 18

    dashed_hline(draw, M, W - M, y, 2, 4, 4)
    y += 14
    sc = 22
    sy = y
    y_end = sudoku_grid(draw, M, sy, sc, yesterday[1], None, thin=1, thick=3, dotted=True,
                        digit=bitmap_digit(2))
    tx = M + sc * N + 3 + 16
    ty = text_at(draw, tx, sy + 8, "yesterday_solution.txt", sub) + 8
    bitmap_text(draw, tx, ty, yesterday[0].isoformat(), 2)
    y = y_end + 16

    dashed_hline(draw, M, W - M, y, 2, 4, 4)
    y += 12
    bitmap(draw, M + 6, y, HEART, 3)
    bitmap(draw, W - M - 6 - 24, y, HEART, 3)
    text_at(draw, W / 2, y + 1, "bozima.log", sub, "center")
    return y + 30


STYLES = {"newspaper": _newspaper, "minimal": _minimal, "pixel": _pixel}


def render(date: dt.date, puzzle, yesterday, style="newspaper") -> Image.Image:
    """yesterday = (date, solution). Returns a 384px wide mode "1" image."""
    img = Image.new("L", (W, 2000), WHITE)
    draw = ImageDraw.Draw(img)
    height = STYLES[style](draw, date, puzzle, yesterday)
    img = img.crop((0, 0, W, int(height)))
    # threshold, no dithering
    return img.point(lambda p: 255 if p >= 128 else 0).convert("1", dither=Image.Dither.NONE)
