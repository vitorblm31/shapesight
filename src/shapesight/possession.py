"""Posse de bola e fase do jogo a partir dos eventos da Metrica."""
from pathlib import Path

import pandas as pd

FPS = 25
SET_PIECE_SECONDS = 5  # quanto tempo após a cobrança ainda conta como bola parada


def load_events(data_dir, game=1):
    """Lê os eventos de uma partida de exemplo (1 ou 2)."""
    name = f"Sample_Game_{game}"
    return pd.read_csv(Path(data_dir) / name / f"{name}_RawEventsData.csv")


def possession(events, frames):
    """Para cada frame, quem tem a bola e se é lance de bola parada.

    Colunas: `team` ("home", "away" ou "stopped") e `set_piece` (bool).
    É uma aproximação: entre a perda e a recuperação, a posse continua
    com o último time.
    """
    changes = []  # (frame, ordem, estado)
    for order, e in enumerate(events.itertuples(index=False)):
        kind, team = e.Type, str(e.Team).lower()
        subtype = "" if pd.isna(e.Subtype) else e.Subtype
        start, end = int(e[4]), int(max(e[4], e[6]))  # Start Frame, End Frame

        if kind in ("PASS", "SHOT", "RECOVERY", "SET PIECE"):
            changes.append((start, order, team))
        stops = kind in ("BALL OUT", "FAULT RECEIVED", "CARD")
        if kind in ("SHOT", "BALL LOST"):
            stops = subtype.endswith(("-GOAL", "-OUT"))
        if stops:
            changes.append((end, order, "stopped"))

    states = pd.Series({frame: state for frame, _, state in sorted(changes)})
    result = pd.DataFrame(index=frames)
    result["team"] = states.reindex(frames, method="ffill").fillna("stopped").to_numpy()

    result["set_piece"] = False
    for start in events.loc[events["Type"] == "SET PIECE", "Start Frame"]:
        result.loc[start:start + SET_PIECE_SECONDS * FPS - 1, "set_piece"] = True
    return result


def phase_for(possession_data, side):
    """Fase do ponto de vista de um time ("home" ou "away")."""
    other = "away" if side == "home" else "home"
    phase = possession_data["team"].map(
        {side: "com_bola", other: "sem_bola", "stopped": "jogo_parado"})
    stopped = phase == "jogo_parado"
    phase[possession_data["set_piece"] & ~stopped] = "bola_parada"
    return phase