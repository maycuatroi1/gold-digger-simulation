from .game_map import GameMap
from .miner import Miner
from .team import Team
from .strategy import Strategy
from .tile_type import TileType
from .constants import (
    GRID_W, GRID_H, MAX_TURNS,
    GOLD_VALUE, SILVER_VALUE, ENERGY_RESTORE, TRAP_DAMAGE,
    TEAM_COLORS,
)


class GameEvent:
    __slots__ = ("x", "y", "text", "color")

    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color


class Game:
    _SPAWN_POSITIONS = [
        [(1, 1), (1, GRID_H - 2)],
        [(GRID_W - 2, 1), (GRID_W - 2, GRID_H - 2)],
    ]

    _EVENT_CONFIG = {
        TileType.GOLD: (f"+{GOLD_VALUE}", (255, 215, 0)),
        TileType.SILVER: (f"+{SILVER_VALUE}", (200, 200, 210)),
        TileType.ENERGY: ("+E", (50, 220, 80)),
        TileType.TRAP: (f"-{TRAP_DAMAGE}", (255, 60, 60)),
    }

    def __init__(self):
        self.game_map = GameMap(GRID_W, GRID_H)
        self.teams = self._create_teams()
        self.turn = 0
        self.finished = False
        self.events = []

    def _create_teams(self):
        teams = []
        for tid in range(2):
            miners = [
                Miner(x, y, tid, mid)
                for mid, (x, y) in enumerate(self._SPAWN_POSITIONS[tid])
            ]
            for m in miners:
                self.game_map.clear_area(m.x, m.y)
            teams.append(Team(tid, miners))
        return teams

    def all_miners(self):
        return [m for t in self.teams for m in t.miners]

    def _occupied_except(self, miner):
        return {m.pos for m in self.all_miners() if m.is_active() and m is not miner}

    def _create_event(self, miner, tile_type):
        config = self._EVENT_CONFIG.get(tile_type)
        if config:
            text, color = config
            self.events.append(GameEvent(miner.x, miner.y, text, color))

    def step(self):
        if self.finished:
            return
        self.turn += 1
        self.events.clear()

        for team in self.teams:
            claimed = set()
            for miner in team.active_miners():
                blocked = self._occupied_except(miner)
                target, parent = Strategy.find_best_target(
                    miner, self.game_map, blocked, claimed
                )
                if target is None:
                    continue
                claimed.add(target)

                next_pos = Strategy.trace_next_step(target, miner.pos, parent)
                if next_pos is None:
                    continue

                miner.move_to(*next_pos)
                tile = self.game_map.get(miner.x, miner.y)
                if tile != TileType.EMPTY:
                    miner.dig(tile)
                    self._create_event(miner, tile)
                    self.game_map.clear(miner.x, miner.y)

                if miner.energy <= 0:
                    miner.alive = False

        active = sum(len(t.active_miners()) for t in self.teams)
        if active == 0 or self.game_map.count_resources() == 0 or self.turn >= MAX_TURNS:
            self.finished = True

    @property
    def winner(self):
        if not self.finished:
            return None
        s0, s1 = self.teams[0].score, self.teams[1].score
        if s0 > s1:
            return 0
        if s1 > s0:
            return 1
        return -1
