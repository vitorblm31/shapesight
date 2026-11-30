"""Builds the interactive page for a 30-second clip of Sample Game 1."""
import sys

sys.path.append("src")

from shapesight.io import load_game
from shapesight.possession import load_events
from shapesight.web import export_html

DATA = "data/metrica/data"

home, away = load_game(DATA)
output = export_html(home, away, load_events(DATA), start=130304)
print(f"Saved to {output}")
