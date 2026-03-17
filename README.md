# Gold Digger - Strategy Simulation

A competitive strategy game simulation built with **Pygame** and **pixel art** rendering. Two teams of miners autonomously compete to collect the most resources on a procedurally generated grid map.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green)

## Gameplay

- **2 teams** (Blue vs Orange), each controlling **2 miners**
- Miners spawn at opposite corners of a **20×14** grid map
- The map is randomly populated with **Gold**, **Silver**, **Traps**, and **Energy** tiles
- Each miner uses a **greedy BFS-based AI** to find the best resource to collect
- The simulation runs automatically — sit back and watch the strategies play out

### Tile Types

| Tile | Symbol | Effect | Spawn Rate |
|------|--------|--------|------------|
| Gold | `G` | +10 score | 8% |
| Silver | `S` | +5 score | 12% |
| Trap | `X` | -15 energy | 6% |
| Energy | `E` | +25 energy (capped at 100) | 5% |

### Energy System

- **Starting energy**: 100 per miner
- **Move**: costs 1 energy per step
- **Dig**: costs 2 energy per action
- A miner **dies** when energy reaches 0

### Win Conditions

The game ends when:
1. All miners are dead
2. All resources (gold + silver) are collected
3. Maximum turns reached (300)

The team with the **highest total score** wins.

## AI Strategy

Each miner independently evaluates targets using:

1. **BFS pathfinding** from current position to all reachable tiles
2. **Greedy scoring**: `resource_value / distance` — prioritizes high-value nearby tiles
3. **Energy awareness**: prioritizes Energy tiles when below 50% health
4. **Team coordination**: miners on the same team claim different targets to avoid overlap
5. **Budget check**: skips targets that cost more energy than available

## Project Structure

```
gold_digger/
├── __init__.py      # Package entry point
├── __main__.py      # python -m gold_digger
├── constants.py     # Game config, colors, dimensions
├── tile_type.py     # TileType enum
├── game_map.py      # Grid generation & tile management
├── miner.py         # Miner entity (move, dig, energy)
├── team.py          # Team grouping & scoring
├── strategy.py      # BFS pathfinding & greedy AI
├── game.py          # Game orchestrator & event system
├── sprites.py       # 12×12 pixel art sprite rendering
├── ui.py            # Side panel (scores, bars, legend)
└── renderer.py      # Pygame loop, drawing, input handling
main.py              # Convenience entry point
```

## Getting Started

### Prerequisites

```bash
pip install pygame
```

### Run

```bash
python main.py
```

or

```bash
python -m gold_digger
```

## Controls

| Key | Action |
|-----|--------|
| `R` | Restart game |
| `ESC` | Quit |
| `Space` | Pause / Resume |
| `+` / `-` | Speed up / slow down (2–30 FPS) |
