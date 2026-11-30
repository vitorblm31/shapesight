"""Leitura do tracking da Metrica Sports (Sample Games 1 e 2)."""
from pathlib import Path

import pandas as pd

# Dimensões assumidas do campo, em metros
PITCH_LENGTH = 105.0
PITCH_WIDTH = 68.0


def load_team(path):
    """Lê o CSV de um time e devolve posições em metros, indexadas por frame."""
    header = pd.read_csv(path, nrows=3, header=None)
    columns = header.iloc[2].tolist()

    # Cada jogador ocupa duas colunas (x, y), mas só a primeira tem nome
    for i in range(3, len(columns), 2):
        name = columns[i]
        columns[i] = f"{name}_x"
        columns[i + 1] = f"{name}_y"

    df = pd.read_csv(path, skiprows=3, header=None, names=columns)
    df = df.rename(columns={"Period": "period", "Frame": "frame", "Time [s]": "time"})
    df = df.set_index("frame")

    # Coordenadas originais vão de 0 a 1
    x_cols = [c for c in df.columns if c.endswith("_x")]
    y_cols = [c for c in df.columns if c.endswith("_y")]
    df[x_cols] *= PITCH_LENGTH
    df[y_cols] *= PITCH_WIDTH
    return df


def load_game(data_dir, game=1):
    """Devolve (mandante, visitante) de uma partida de exemplo (1 ou 2)."""
    folder = Path(data_dir) / f"Sample_Game_{game}"
    prefix = f"Sample_Game_{game}_RawTrackingData"
    home = load_team(folder / f"{prefix}_Home_Team.csv")
    away = load_team(folder / f"{prefix}_Away_Team.csv")
    return home, away
