"""ESC/POS raster printing (GS v 0), 384 dots wide."""

from PIL import Image, ImageOps

WIDTH = 384
STRIP_ROWS = 128  # strip height, so cheap printers don't overflow their buffer

ESC_INIT = b"\x1b@"


def to_escpos(img: Image.Image, feed_lines: int = 5) -> bytes:
    if img.width != WIDTH:
        raise ValueError(f"image width must be {WIDTH}, got {img.width}")
    # in mode "1" tobytes() 1 = white; in ESC/POS 1 = black -> invert
    bw = ImageOps.invert(img.convert("L")).convert("1", dither=Image.Dither.NONE)
    bpr = WIDTH // 8
    out = bytearray(ESC_INIT)
    for top in range(0, bw.height, STRIP_ROWS):
        strip = bw.crop((0, top, WIDTH, min(top + STRIP_ROWS, bw.height)))
        h = strip.height
        out += b"\x1dv0\x00" + bytes([bpr & 0xFF, bpr >> 8, h & 0xFF, h >> 8])
        out += strip.tobytes()
    out += b"\x1bd" + bytes([feed_lines])  # no cutter: feed a few blank lines instead
    return bytes(out)


def print_image(img: Image.Image, device: str = "/dev/usb/lp0") -> None:
    with open(device, "wb") as f:
        f.write(to_escpos(img))
