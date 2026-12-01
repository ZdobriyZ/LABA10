#!/bin/sh
# Run from the weather-cli project directory.
python main.py --input data/input.txt --mode process --min-mm 10
python main.py --input data/input.txt --mode process --celsius-to-fahrenheit
python main.py --input data/input.txt --mode analyze --reference 15
python main.py --input data/input.txt --mode stats
