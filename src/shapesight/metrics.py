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


def own_depth(team):
    """Jogadores de linha, distância ao próprio gol (x) e posição lateral (y)."""
    goalkeeper = find_goalkeeper(team)
    outfield = [p for p in player_names(team) if p != goalkeeper]
    x = team[[f"{p}_x" for p in outfield]].to_numpy(copy=True)
    y = team[[f"{p}_y" for p in outfield]].to_numpy(copy=True)

    # Os times trocam de lado: mede x sempre a partir do próprio gol
    for period in team["period"].unique():
        mask = (team["period"] == period).to_numpy()
        keeper_x = team.loc[mask, f"{goalkeeper}_x"].dropna().iloc[0]
        if keeper_x > PITCH_LENGTH / 2:
            x[mask] = PITCH_LENGTH - x[mask]
    return outfield, x, y


def defender_mask(team, phase, line_size=4, manual=None):
    """Marca, em cada frame, quem são os defensores (frames x jogadores de linha).

    Em cada tempo, ordena os jogadores pela distância média ao próprio gol
    nos momentos sem a bola. Os `line_size` mais recuados que estão em campo
    são os defensores, então o grupo só muda com substituição ou no intervalo.
    `manual` aceita os números das camisas, por exemplo [15, 16, 20, 21].
    """
    outfield, x, _ = own_depth(team)
    on_pitch = ~np.isnan(x)
    result = np.zeros_like(on_pitch)

    if manual is not None:
        chosen = [outfield.index(f"Player{n}") for n in manual]
        result[:, chosen] = True
        return result & on_pitch

    without_ball = (phase == "sem_bola").to_numpy()
    for period in team["period"].unique():
        in_period = (team["period"] == period).to_numpy()
        average = pd.DataFrame(x[in_period & without_ball]).mean()
        order = average.sort_values().dropna().index.to_numpy()
        present = on_pitch[np.ix_(in_period, order)]
        chosen = present & (present.cumsum(axis=1) <= line_size)
        result[np.ix_(in_period, order)] = chosen
    return result


def defense_metrics(team, mask):
    """Altura média e desalinhamento (m) dos defensores marcados em `mask`."""
    _, x, _ = own_depth(team)
    depth = pd.DataFrame(np.where(mask, x, np.nan), index=team.index)
    return pd.DataFrame({
        "defense_height": depth.mean(axis=1),
        # distância entre o defensor mais adiantado e o mais recuado
        "misalignment": depth.max(axis=1) - depth.min(axis=1),
    })


def team_metrics(team, line_size=4):
    """Última linha, largura, profundidade (m) e área ocupada (m²).

    A última linha são os `line_size` jogadores mais recuados em cada frame.
    Se o goleiro for substituído, esta versão não detecta a troca.
    """
    _, x, y = own_depth(team)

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
