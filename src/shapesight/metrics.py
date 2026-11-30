"""Métricas de compactação e linha defensiva, calculadas frame a frame."""
import numpy as np
import pandas as pd
from scipy.spatial import ConvexHull

from shapesight.io import PITCH_LENGTH


def player_names(team):
    """Nomes dos jogadores presentes no DataFrame (sem a bola)."""
    return [c[:-2] for c in team.columns if c.endswith("_x") and c != "Ball_x"]


def find_goalkeeper(team):
    """Assume que o goleiro é quem está mais longe do meio-campo no 1º frame."""
    first = team.iloc[0]
    distance = {p: abs(first[f"{p}_x"] - PITCH_LENGTH / 2) for p in player_names(team)}
    return pd.Series(distance).idxmax()


def team_metrics(team, line_size=4):
    """Altura da linha, largura, profundidade (m) e área ocupada (m²).

    A linha defensiva são os `line_size` jogadores de linha mais recuados.
    Se o goleiro for substituído, esta versão não detecta a troca.
    """
    goalkeeper = find_goalkeeper(team)
    outfield = [p for p in player_names(team) if p != goalkeeper]
    x = team[[f"{p}_x" for p in outfield]].to_numpy()
    y = team[[f"{p}_y" for p in outfield]].to_numpy()

    # Os times trocam de lado: mede x sempre a partir do próprio gol
    for period in team["period"].unique():
        mask = (team["period"] == period).to_numpy()
        keeper_x = team.loc[mask, f"{goalkeeper}_x"].dropna().iloc[0]
        if keeper_x > PITCH_LENGTH / 2:
            x[mask] = PITCH_LENGTH - x[mask]

    rows = []
    for xs, ys in zip(x, y):
        on_pitch = ~np.isnan(xs) & ~np.isnan(ys)
        points = np.column_stack([xs[on_pitch], ys[on_pitch]])
        if len(points) < max(line_size, 3):
            rows.append((np.nan, np.nan, np.nan, np.nan))
            continue
        line_height = np.sort(points[:, 0])[:line_size].mean()
        depth, width = np.ptp(points, axis=0)
        area = ConvexHull(points).volume  # em 2D, "volume" é a área
        rows.append((line_height, width, depth, area))

    result = pd.DataFrame(
        rows, columns=["line_height", "width", "depth", "area"], index=team.index
    )
    result.insert(0, "period", team["period"])
    result.insert(1, "time", team["time"])
    return result