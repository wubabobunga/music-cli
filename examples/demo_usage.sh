#!/usr/bin/env bash
set -e

python3 main.py --help
python3 main.py -i data/input.json --genre Rock --max-duration 210 --mode process -v
python3 main.py -i data/input.json --bpm 110 150 --mode analyze
python3 main.py -i data/input.json --mode stats
