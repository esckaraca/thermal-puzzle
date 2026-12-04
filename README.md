# thermal-puzzle

A small Python app that prints a daily **6x6 mini sudoku** on a cheap USB receipt printer driven by a Raspberry Pi.

<p>
  <img src="docs/example-newspaper.png" width="200" alt="newspaper style">
  <img src="docs/example-minimal.png" width="200" alt="minimal style">
  <img src="docs/example-pixel.png" width="200" alt="pixel style">
</p>

- The puzzle is seeded by the date: the same day always gives the same sudoku, so it is reproducible.
- Every puzzle is checked by a solver to have exactly one solution.
- Yesterday's solution is printed at the bottom (nothing is stored; yesterday's puzzle is regenerated from its date).
- Three designs: `newspaper`, `minimal`, `pixel`.
- Everything is printed as an image instead of using the printer's built-in fonts, so any font and character works, with no code page issues.

## Hardware

- Raspberry Pi (tested on a Pi 4 with Raspberry Pi OS Lite 64-bit)
- ESC/POS compatible 58 mm receipt printer with USB (384 dots wide, 203 dpi)
- A roll of receipt paper, a USB cable, power adapters for the Pi and the printer

On printers without a cutter a few blank lines are fed after printing and the paper is torn off by hand.

## How it works

```
generate sudoku (date seed) → draw a 384px black-and-white image with Pillow → write it to /dev/usb/lp0 as ESC/POS GS v 0 raster
```

The image is sent in 128-row strips so cheap printers don't overflow their buffer.

## Setup (Pi)

```sh
sudo apt install python3-pil        # or: pip install -r requirements.txt
sudo usermod -aG lp $USER           # permission to write to /dev/usb/lp0; log in again afterwards
```

With the printer plugged in, it should show up as `/dev/usb/lp0` through the `usblp` driver (`ls -l /dev/usb/lp0`).

To copy the code to the Pi:

```sh
PI_HOST=user@raspberrypi.local ./deploy.sh
```

## Usage

```sh
# On the Pi: print today's sudoku
python3 -m thermal_puzzle --style pixel

# A specific day's sudoku
python3 -m thermal_puzzle --date 2026-12-31 --style newspaper

# Without a printer (e.g. on a laptop): only write a PNG preview
python3 -m thermal_puzzle --style minimal --preview out.png
```

| Option | Description |
|---|---|
| `--date YYYY-MM-DD` | Date of the puzzle (default: today) |
| `--style` | `newspaper`, `minimal` or `pixel` (default: `newspaper`) |
| `--preview PNG` | Save a PNG instead of printing |
| `--device` | Printer device (default: `/dev/usb/lp0`) |

## Project layout

```
thermal_puzzle/
  __main__.py   command line
  sudoku.py     6x6 generator and unique-solution checker
  render.py     384px drawing with Pillow, three styles
  printer.py    ESC/POS raster printing
fonts/          Old Standard TT, Space Grotesk, Pixelify Sans
deploy.sh       copy to the Pi with rsync
```

## License

The code is MIT licensed (see [LICENSE](LICENSE)). The fonts in `fonts/` are distributed under the SIL Open Font License 1.1; their license texts are next to them.

---

A build-in-public project for [bozima.log](https://www.instagram.com/bozima.log/).
