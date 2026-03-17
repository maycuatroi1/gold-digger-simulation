import random

from .tile_type import TileType


class GameMap:
    _DISTRIBUTION = [
        (TileType.GOLD, 0.08),
        (TileType.SILVER, 0.12),
        (TileType.TRAP, 0.06),
        (TileType.ENERGY, 0.05),
    ]

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[TileType.EMPTY] * width for _ in range(height)]
        self._generate()

    def _generate(self):
        for y in range(self.height):
            for x in range(self.width):
                r = random.random()
                cumulative = 0
                for tile_type, prob in self._DISTRIBUTION:
                    cumulative += prob
                    if r < cumulative:
                        self.grid[y][x] = tile_type
                        break

    def get(self, x, y):
        if self.in_bounds(x, y):
            return self.grid[y][x]
        return None

    def clear(self, x, y):
        self.grid[y][x] = TileType.EMPTY

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def clear_area(self, cx, cy, radius=1):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if self.in_bounds(cx + dx, cy + dy):
                    self.clear(cx + dx, cy + dy)

    def count_resources(self):
        return sum(
            1 for row in self.grid for tile in row
            if tile in (TileType.GOLD, TileType.SILVER)
        )
