from collections import deque

from .constants import DIRECTIONS, MOVE_COST, DIG_COST, INITIAL_ENERGY, GOLD_VALUE, SILVER_VALUE, ENERGY_RESTORE
from .tile_type import TileType


class Strategy:
    _VALUE_MAP = {
        TileType.GOLD: GOLD_VALUE,
        TileType.SILVER: SILVER_VALUE,
    }

    @staticmethod
    def bfs(start, game_map, blocked):
        dist = {start: 0}
        parent = {start: None}
        queue = deque([start])
        while queue:
            cx, cy = queue.popleft()
            for dx, dy in DIRECTIONS:
                nx, ny = cx + dx, cy + dy
                if (
                    game_map.in_bounds(nx, ny)
                    and (nx, ny) not in dist
                    and (nx, ny) not in blocked
                ):
                    dist[(nx, ny)] = dist[(cx, cy)] + 1
                    parent[(nx, ny)] = (cx, cy)
                    queue.append((nx, ny))
        return dist, parent

    @classmethod
    def _tile_value(cls, tile_type, energy):
        if tile_type in cls._VALUE_MAP:
            return cls._VALUE_MAP[tile_type]
        if tile_type == TileType.ENERGY:
            return ENERGY_RESTORE if energy < INITIAL_ENERGY * 0.5 else 2
        return 0

    @classmethod
    def find_best_target(cls, miner, game_map, blocked, claimed):
        dist, parent = cls.bfs(miner.pos, game_map, blocked)
        best_score = float("-inf")
        best_pos = None

        for (x, y), d in dist.items():
            if d == 0 or (x, y) in claimed:
                continue
            tile = game_map.get(x, y)
            if tile in (TileType.EMPTY, TileType.TRAP):
                continue
            value = cls._tile_value(tile, miner.energy)
            cost = d * MOVE_COST + DIG_COST
            if cost >= miner.energy:
                continue
            score = value / max(d, 1)
            if score > best_score:
                best_score = score
                best_pos = (x, y)

        if best_pos is None:
            for (x, y), d in dist.items():
                tile = game_map.get(x, y)
                if tile == TileType.ENERGY and (x, y) not in claimed:
                    if d * MOVE_COST + DIG_COST < miner.energy:
                        best_pos = (x, y)
                        break

        return best_pos, parent

    @staticmethod
    def trace_next_step(target, start, parent):
        if target not in parent:
            return None
        path = []
        current = target
        while current != start:
            path.append(current)
            current = parent[current]
        return path[-1] if path else None
