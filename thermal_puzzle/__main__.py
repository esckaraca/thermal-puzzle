import argparse
import datetime as dt

from . import sudoku
from .render import STYLES, render


def main():
    p = argparse.ArgumentParser(prog="thermal_puzzle", description="Print today's mini sudoku.")
    p.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today(),
                   help="YYYY-MM-DD (default: today)")
    p.add_argument("--style", choices=sorted(STYLES), default="newspaper")
    p.add_argument("--preview", metavar="PNG", help="save a PNG instead of printing")
    p.add_argument("--device", default="/dev/usb/lp0", help="printer device (default: /dev/usb/lp0)")
    args = p.parse_args()

    puzzle, _ = sudoku.generate(args.date)
    y_date = args.date - dt.timedelta(days=1)
    _, y_solution = sudoku.generate(y_date)
    img = render(args.date, puzzle, (y_date, y_solution), args.style)

    if args.preview:
        img.save(args.preview)
        print(f"{args.preview} ({img.width}x{img.height}px, {img.height / 8:.0f}mm)")
    else:
        from .printer import print_image
        print_image(img, args.device)
        print(f"printed: {args.date} / {args.style} ({img.height / 8:.0f}mm)")


if __name__ == "__main__":
    main()
