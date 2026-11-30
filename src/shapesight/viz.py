"""Desenho do campo com a área ocupada e a linha defensiva."""
import numpy as np
from mplsoccer import Pitch
from scipy.spatial import ConvexHull

from shapesight.io import PITCH_LENGTH, PITCH_WIDTH
from shapesight.metrics import find_goalkeeper, player_names

COLORS = {"home": "#d62728", "away": "#1f77b4"}


def positions(team, frame, names):
    """Posições (x, y) de quem está em campo no frame informado."""
    row = team.loc[frame]
    points = np.array([[row[f"{p}_x"], row[f"{p}_y"]] for p in names], dtype=float)
    return points[~np.isnan(points).any(axis=1)]


def plot_frame(home, away, frame, focus="home", line_size=4):
    """Mostra os dois times e destaca o formato do time em `focus`."""
    pitch = Pitch(pitch_type="custom", pitch_length=PITCH_LENGTH,
                  pitch_width=PITCH_WIDTH, line_color="#999999")
    fig, ax = pitch.draw(figsize=(10.5, 6.8))
    teams = {"home": home, "away": away}

    for side, team in teams.items():
        p = positions(team, frame, player_names(team))
        # A Metrica conta y de cima para baixo, por isso a inversão
        ax.scatter(p[:, 0], PITCH_WIDTH - p[:, 1], s=110, color=COLORS[side], zorder=3)

    team = teams[focus]
    goalkeeper = find_goalkeeper(team)
    outfield = [n for n in player_names(team) if n != goalkeeper]
    p = positions(team, frame, outfield)

    hull = ConvexHull(p)
    corners = p[hull.vertices]
    ax.fill(corners[:, 0], PITCH_WIDTH - corners[:, 1], color=COLORS[focus], alpha=0.18)

    period = team.loc[frame, "period"]
    keeper_x = team.loc[team["period"] == period, f"{goalkeeper}_x"].dropna().iloc[0]
    flipped = keeper_x > PITCH_LENGTH / 2
    depth = PITCH_LENGTH - p[:, 0] if flipped else p[:, 0]
    line_height = np.sort(depth)[:line_size].mean()
    line_x = PITCH_LENGTH - line_height if flipped else line_height
    ax.axvline(line_x, color=COLORS[focus], linestyle="--", linewidth=2)

    ball = home.loc[frame, ["Ball_x", "Ball_y"]].to_numpy(dtype=float)
    if not np.isnan(ball).any():
        ax.scatter(ball[0], PITCH_WIDTH - ball[1], s=50, color="black", zorder=4)

    ax.set_title(f"Linha: {line_height:.1f} m do próprio gol  |  Área: {hull.volume:.0f} m²")
    return fig, ax