# ShapeSight

Team shape and defensive line analysis in football.

ShapeSight turns player tracking data into frame-by-frame measures of how compact a team is and how its defence behaves, with and without the ball. The current version works with tracking data; extracting positions from match video is the next stage.

![ShapeSight interactive view](assets/exemplo.png)

The interface is currently in Portuguese.

## Features

- Interactive HTML page with pitch animation, playback controls and live metrics
- Fixed defenders highlighted on the pitch, so a player stepping out of line is visible
- Match phase for each team: in possession, out of possession, set piece or stoppage
- Static pitch plots with mplsoccer

## Metrics

All distances are in metres, measured on a 105 x 68 pitch. Goalkeepers are excluded.

| Metric | Definition |
|---|---|
| Defence height | Mean distance of the defenders from their own goal |
| Misalignment | Distance between the most advanced and the deepest defender |
| Last line | Mean distance of the four deepest outfield players in each frame |
| Width | Lateral spread of the outfield players |
| Depth | Longitudinal spread of the outfield players |
| Area | Convex hull of the outfield players, in square metres |

Defenders are the four players who, on average, sit deepest while their team is out of possession in each half. They can also be set by hand through the `defenders` argument of `export_html`.

## Getting started

Commands for Windows PowerShell:

```powershell
git clone https://github.com/vitorblm31/shapesight.git
cd shapesight
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
git clone https://github.com/metrica-sports/sample-data.git data\metrica
.venv\Scripts\python example.py
start assets\lance.html
```

## Project structure

```
src/shapesight/
    io.py            tracking data loading
    metrics.py       team shape and defence metrics
    possession.py    possession and match phase from event data
    viz.py           static pitch plots
    web.py           interactive page export
    template.html    page layout
```

## Limitations

- Possession is estimated from event data. Between a loss and a recovery it stays with the last team.
- A set piece is counted for 5 seconds after it is taken.
- Defender identification is automatic and may be wrong after substitutions or with back threes and fives.
- A goalkeeper substitution is not detected.
- Only Metrica Sample Games 1 and 2 are supported.

## Roadmap

- [x] Metrics from tracking data
- [x] Possession and match phases
- [x] Interactive visualisation
- [ ] Distance between defence, midfield and attack
- [ ] Player detection and tracking from video
- [ ] Pitch homography and 2D radar

## Data

[Metrica Sports sample data](https://github.com/metrica-sports/sample-data), not included in this repository. The demo page in `assets` embeds a short clip of it.

## License

[AGPL-3.0](LICENSE)
