"""Gera uma página HTML interativa (arquivo único) de um trecho do jogo."""
import json
from pathlib import Path

import numpy as np

from shapesight.io import PITCH_LENGTH, PITCH_WIDTH
from shapesight.metrics import find_goalkeeper, player_names, team_metrics

FPS = 25  # frequência do tracking da Metrica


def _clean(values, digits=2):
    """Converte para lista, trocando NaN por None (null no JSON)."""
    return [None if np.isnan(v) else round(float(v), digits) for v in values]


def _team_payload(team, frames):
    goalkeeper = find_goalkeeper(team)
    names = player_names(team)
    metrics = team_metrics(team).loc[frames]
    period = team.loc[frames[0], "period"]
    keeper_x = team.loc[team["period"] == period, f"{goalkeeper}_x"].dropna().iloc[0]

    clip = team.loc[frames]
    positions = [
        [_clean(row[i:i + 2]) for i in range(0, len(row), 2)]
        for row in clip[[f"{n}_{a}" for n in names for a in "xy"]].to_numpy()
    ]
    return {
        "goalkeeper": names.index(goalkeeper),
        "numbers": [n.replace("Player", "") for n in names],
        "flipped": bool(keeper_x > PITCH_LENGTH / 2),
        "positions": positions,
        "metrics": {k: _clean(metrics[k], 1)
                    for k in ["line_height", "width", "depth", "area"]},
    }


def export_html(home, away, start, seconds=30, output="assets/lance.html", step=2):
    """Salva o trecho que começa no frame `start` (um único tempo de jogo)."""
    frames = home.loc[start:start + seconds * FPS - 1].index[::step]
    if home.loc[frames, "period"].nunique() != 1:
        raise ValueError("Escolha um trecho dentro de um único tempo.")

    data = {
        "pitch": [PITCH_LENGTH, PITCH_WIDTH],
        "fps": FPS / step,
        "time": _clean(home.loc[frames, "time"]),
        "ball": [_clean(b) for b in home.loc[frames, ["Ball_x", "Ball_y"]].to_numpy()],
        "teams": {"home": _team_payload(home, frames),
                  "away": _team_payload(away, frames)},
    }
    template = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace("__DATA__", json.dumps(data)), encoding="utf-8")
    return output