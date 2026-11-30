"""Gera uma página HTML interativa (arquivo único) de um trecho do jogo."""
import json
from pathlib import Path

import numpy as np

from shapesight.io import PITCH_LENGTH, PITCH_WIDTH
from shapesight.metrics import find_goalkeeper, player_names, team_metrics
from shapesight.metrics import defender_mask, defense_metrics, own_depth
from shapesight.possession import phase_for, possession

FPS = 25  # frequência do tracking da Metrica


def _clean(values, digits=2):
    """Converte para lista, trocando NaN por None (null no JSON)."""
    return [None if np.isnan(v) else round(float(v), digits) for v in values]


def _team_payload(team, frames, phase, line_size, manual):
    goalkeeper = find_goalkeeper(team)
    names = player_names(team)
    mask = defender_mask(team, phase, line_size, manual)
    metrics = team_metrics(team, line_size).join(defense_metrics(team, mask)).loc[frames]
    # posição de cada defensor dentro da lista completa de jogadores
    columns = np.array([names.index(p) for p in own_depth(team)[0]])
    rows = team.index.get_indexer(frames)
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
        "defenders": [columns[mask[r]].tolist() for r in rows],
        "phase": phase.loc[frames].tolist(),
        "metrics": {k: _clean(metrics[k], 1)
                    for k in ["defense_height", "misalignment", "line_height",
                              "width", "depth", "area"]},
    }


def export_html(home, away, events, start, seconds=30,
                output="assets/lance.html", step=2, line_size=4, defenders=None):
    """Salva o trecho que começa no frame `start` (um único tempo de jogo).

    `defenders` permite escolher à mão, por exemplo {"away": [15, 16, 20, 21]}.
    """
    frames = home.loc[start:start + seconds * FPS - 1].index[::step]
    if home.loc[frames, "period"].nunique() != 1:
        raise ValueError("Escolha um trecho dentro de um único tempo.")

    ball_owner = possession(events, home.index)
    defenders = defenders or {}
    teams = {}
    for side, team in (("home", home), ("away", away)):
        teams[side] = _team_payload(team, frames, phase_for(ball_owner, side),
                                    line_size, defenders.get(side))

    data = {
        "pitch": [PITCH_LENGTH, PITCH_WIDTH],
        "fps": FPS / step,
        "time": _clean(home.loc[frames, "time"]),
        "ball": [_clean(b) for b in home.loc[frames, ["Ball_x", "Ball_y"]].to_numpy()],
        "teams": teams,
    }
    template = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace("__DATA__", json.dumps(data)), encoding="utf-8")
    return output
