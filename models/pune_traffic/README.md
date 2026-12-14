# Pune Traffic Bottleneck — Multi-Lane Nagel-Schreckenberg ABM

An Agent-Based Model (ABM) built with **Project Mesa** (`mesa.discrete_space`, `PropertyLayer`, `DataCollector`, `SolaraViz`, and `SpaceRenderer`) simulating multi-lane highway traffic encountering a metro construction bottleneck inspired by Pune arterial corridors.

> **Visual Preview:** Replace the placeholder below after saving a dashboard screenshot as `screenshot.png` in this folder.
>
> `![Pune Traffic Bottleneck SolaraViz Dashboard](screenshot.png)`

## Motivation

Urban road corridors frequently narrow from 3 lanes down to 1 active lane during metro viaduct construction. Even when average vehicle density appears moderate, sudden lane drops trigger **backward-propagating stop-and-go shockwaves** and sharp throughput collapse.

This model explores how local driver rules—acceleration, safe braking, early zipper-merging, and random driver dawdling—produce macro-level congestion patterns using modern Mesa APIs.

## Modern Mesa APIs Demonstrated

| Mesa Component | Usage in This Model |
| :--- | :--- |
| `OrthogonalMooreGrid` | 3-lane highway grid (`60 × 3`, `torus=False`, `capacity=1`) preventing vertical lane wrap-around while supporting horizontal ring-road wrap-around. |
| `CellAgent` | `VehicleAgent` moves cleanly via `self.cell` rather than legacy `(x, y)` tuples. |
| `PropertyLayer` | Boolean `"blocked"` terrain layer marking metro construction barricades on outer lanes (`y = 0` and `y = 2`). |
| `AgentSet` Two-Phase Activation | `shuffle_do("change_lane")` followed by parallel `do("plan_move")` and `do("execute_move")` to prevent random-order stalling artifacts. |
| `DataCollector` | Tracks live `Moving`, `Jammed`, `Avg Speed`, and `Throughput` across simulation steps. |
| `SolaraViz` + `SpaceRenderer` | Interactive Altair-backed space rendering with `AgentPortrayalStyle`, `PropertyLayerStyle`, live sliders, and real-time line charts. |

## Model Mechanics

Each simulation step runs in **two distinct phases** so vehicles react consistently without artificial flickering jams:

### Phase 1: Lateral Lane Changing (`change_lane`)
Executed via `self.agents.shuffle_do("change_lane")` so two vehicles in outer lanes never merge into the same middle-lane cell simultaneously:
1. **Early Zipper-Merge:** When a vehicle detects a barricade within 8 cells ahead in its current lane, it checks adjacent unblocked lanes and merges early whenever a safe rear gap is available.
2. **Safe Overtaking:** On open road segments, if a vehicle's forward gap is smaller than its desired speed (`min(speed + 1, max_speed)`), it switches to an adjacent clear lane that offers greater forward clearance and a safe rear gap (`>= 2` cells).

### Phase 2: Longitudinal Nagel-Schreckenberg Update (`plan_move` → `execute_move`)
Executed synchronously across all vehicles using the current grid snapshot:
1. **Acceleration:** Increase speed by 1 up to `max_speed`.
2. **Braking:** Cap speed at the number of empty, unblocked cells ahead (`gap_ahead`) to guarantee zero collisions.
3. **Random Dawdling (`p_slow`):** With probability `p_slow`, moving vehicles randomly decrease speed by 1, modeling driver reaction variance and generating realistic phantom shockwaves.
4. **Motion:** Advance `next_speed` cells forward (wrapping around the highway ring) and record bottleneck exit throughput.

## Project Structure

```text
models/pune_traffic/
├── model.py      # VehicleAgent & PuneTrafficModel (NaSch physics + DataCollector)
├── app.py        # SolaraViz interactive dashboard (SpaceRenderer + live plots)
├── run.py        # Headless CLI runner with ASCII road visualization
└── README.md     # Model documentation
```

## Parameters

| Parameter | Default | Interactive Range | Description |
| :--- | :---: | :---: | :--- |
| `width` | `60` | Fixed | Highway length in cells (wraps horizontally). |
| `height` | `3` | Fixed | Number of traffic lanes (`y = 0, 1, 2`). |
| `n_vehicles` | `45` | `10 – 110` (step `5`) | Total number of vehicles spawned on unblocked cells. |
| `bottleneck_start` | `36` | Fixed | Starting `x`-coordinate of the metro barricade. |
| `bottleneck_end` | `44` | `37 – 54` (step `1`) | Ending `x`-coordinate of the metro barricade. |
| `max_speed` | `4` | Fixed | Maximum cells a vehicle can travel per step. |
| `p_slow` | `0.15` | `0.00 – 0.50` (step `0.05`) | Probability of random driver slowdown (dawdling). |
| `rng` | `42` | Fixed | Random seed for deterministic reproducibility. |

## Tracked Metrics

| Metric | Definition |
| :--- | :--- |
| **Moving** | Count of vehicles with `speed > 0` in the current step. |
| **Jammed** | Count of vehicles with `speed == 0` (`is_stalled == True`). |
| **Avg Speed** | Mean speed across all vehicles (`0.0` to `max_speed`). |
| **Throughput** | Number of vehicles exiting the bottleneck (`x = bottleneck_end`) per step. |

## How to Run

### 1. Install Dependencies
Ensure you are using Python 3.12+ inside a virtual environment with Mesa 3.3+ (or Mesa 4.0 dev):

```bash
pip install mesa altair solara
```

### 2. Run the Interactive Dashboard (Recommended)
From the `models/pune_traffic/` directory:

```bash
solara run app.py
```

- **Green Arrows (`>`):** Free-flowing traffic (`speed >= 2`)
- **Yellow Arrows (`>`):** Slow / crawling traffic (`speed == 1`)
- **Red Circles (`o`):** Jammed vehicles (`speed == 0`)
- **Orange Cells:** Metro construction barricades (Lanes `0` and `2` closed)

### 3. Run the Terminal Simulation
For quick headless verification and ASCII snapshots:

```bash
python run.py
```

## Experiments to Try

- **Phase Transition (Fundamental Diagram):** Start at `n_vehicles = 20` (mostly free flow, high `Avg Speed`) and raise `n_vehicles` past `55–70` to observe a sharp drop in `Avg Speed` as the bottleneck queue spills backward across the entire highway.
- **Phantom Jams via Dawdling:** Keep `n_vehicles = 45` and increase `p_slow` from `0.05` to `0.35` to watch secondary stop-and-go waves form even far upstream of the barricade.
- **Bottleneck Length Sensitivity:** Extend `bottleneck_end` from `40` to `52` and compare how long it takes for the single-lane queue to clear after vehicles merge.

## Future Extensions

- Heterogeneous vehicle classes (2-wheelers, autos, cars, buses) with distinct `max_speed` and lane-changing aggressiveness.
- `batch_run` parameter sweep plotting the full density-vs-flow Fundamental Diagram.
- Migration to Mesa 4.0 reactive `DataRecorder` / `DataRegistry` once finalized.
