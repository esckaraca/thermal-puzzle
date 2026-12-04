#!/bin/sh
# Copies the code to the Pi: ./deploy.sh
# Target: the PI_HOST environment variable (ssh host alias or user@address).
#   PI_HOST=pi@raspberrypi.local ./deploy.sh
set -e
cd "$(dirname "$0")"
PI_HOST=${PI_HOST:-bozima-pi}
rsync -av --delete \
  --exclude .venv --exclude __pycache__ --exclude '*.png' \
  thermal_puzzle fonts "$PI_HOST":~/thermal-puzzle/
