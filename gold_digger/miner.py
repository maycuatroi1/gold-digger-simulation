from .constants import (
    INITIAL_ENERGY, MOVE_COST, DIG_COST,
    GOLD_VALUE, SILVER_VALUE, TRAP_DAMAGE, ENERGY_RESTORE,
)
from .tile_type import TileType


class Miner:
    _SCORE_MAP = {TileType.GOLD: GOLD_VALUE, TileType.SILVER: SILVER_VALUE}
    _ENERGY_MAP = {TileType.TRAP: -TRAP_DAMAGE, TileType.ENERGY: ENERGY_RESTORE}

    def __init__(self, x, y, team_id, miner_id):
        self.x = x
        self.y = y
        self.team_id = team_id
        self.miner_id = miner_id
        self.energy = INITIAL_ENERGY
        self.score = 0
        self.alive = True

    @property
    def pos(self):
        return (self.x, self.y)

    def move_to(self, x, y):
        self.x = x
        self.y = y
        self.energy -= MOVE_COST

    def dig(self, tile_type):
        self.energy -= DIG_COST
        self.score += self._SCORE_MAP.get(tile_type, 0)
        self.energy = min(
            self.energy + self._ENERGY_MAP.get(tile_type, 0),
            INITIAL_ENERGY,
        )

    def is_active(self):
        return self.alive and self.energy > 0
