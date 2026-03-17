import pygame
import random

from .tile_type import TileType
from .constants import CELL_SIZE, TEAM_COLORS

_SPRITE_SIZE = 12
_SPRITE_SCALE = CELL_SIZE - 4

_MINER_DATA = [
    "....HHHH....",
    "...HHHHHH...",
    "...HHHHHH...",
    "....sffs....",
    "....ssss....",
    "..HBBBBBBH..",
    "...BBBBBB...",
    "....BBBB....",
    "....B..B....",
    "...BB..BB...",
    "...LL..LL...",
    "...LL..LL...",
]

_GOLD_DATA = [
    "............",
    "....yyyy....",
    "...yYYYYy...",
    "..yYYYYYYy..",
    "..yYWWWWYy..",
    "..yYWWWWYy..",
    "..yYWWWWYy..",
    "..yYYYYYYy..",
    "...yYYYYy...",
    "....yyyy....",
    "............",
    "............",
]

_SILVER_DATA = [
    "............",
    ".....ss.....",
    "....sSSs....",
    "...sSWWSs...",
    "..sSWWWWSs..",
    ".sSWWWWWWSs.",
    "..sSWWWWSs..",
    "...sSWWSs...",
    "....sSSs....",
    ".....ss.....",
    "............",
    "............",
]

_TRAP_DATA = [
    "............",
    ".RR......RR.",
    "..Rr....rR..",
    "...Rr..rR...",
    "....RrrR....",
    ".....RR.....",
    "....RrrR....",
    "...Rr..rR...",
    "..Rr....rR..",
    ".RR......RR.",
    "............",
    "............",
]

_ENERGY_DATA = [
    "............",
    "......GG....",
    ".....GGg....",
    "....GGg.....",
    "...GGg......",
    "..GGGGGGGg..",
    "......gGG...",
    ".....gGG....",
    "....gGG.....",
    "...gGG......",
    "..gGG.......",
    "............",
]

_GOLD_PALETTE = {"y": (180, 140, 20), "Y": (255, 215, 0), "W": (255, 245, 140)}
_SILVER_PALETTE = {"s": (100, 100, 115), "S": (170, 170, 185), "W": (220, 220, 235)}
_TRAP_PALETTE = {"R": (200, 40, 40), "r": (140, 25, 25)}
_ENERGY_PALETTE = {"G": (40, 220, 80), "g": (25, 160, 50)}

_TILE_SPRITE_CONFIG = {
    TileType.GOLD: (_GOLD_DATA, _GOLD_PALETTE),
    TileType.SILVER: (_SILVER_DATA, _SILVER_PALETTE),
    TileType.TRAP: (_TRAP_DATA, _TRAP_PALETTE),
    TileType.ENERGY: (_ENERGY_DATA, _ENERGY_PALETTE),
}

_MINER_SKIN = {"s": (230, 190, 150), "f": (50, 35, 25), "L": (70, 50, 35)}


def _miner_palette(team_color):
    r, g, b = team_color
    palette = {
        "H": team_color,
        "B": (max(r - 40, 0), max(g - 40, 0), max(b - 40, 0)),
    }
    palette.update(_MINER_SKIN)
    return palette


class SpriteManager:
    def __init__(self):
        self._cache = {}
        self._build_all()

    def _build_surface(self, data, palette, target_size=_SPRITE_SCALE):
        size = len(data)
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        for y, row in enumerate(data):
            for x, ch in enumerate(row):
                if ch in palette:
                    surface.set_at((x, y), palette[ch])
        return pygame.transform.scale(surface, (target_size, target_size))

    def _build_ground_variants(self):
        base = (30, 32, 38)
        variants = []
        for i in range(4):
            surface = pygame.Surface((_SPRITE_SIZE, _SPRITE_SIZE))
            surface.fill(base)
            rng = random.Random(i * 42)
            for _ in range(4):
                px, py = rng.randint(0, 11), rng.randint(0, 11)
                v = rng.randint(25, 42)
                surface.set_at((px, py), (v, v + 2, v + 5))
            variants.append(pygame.transform.scale(surface, (CELL_SIZE, CELL_SIZE)))
        self._cache["ground"] = variants

    def _build_all(self):
        self._build_ground_variants()
        for tile_type, (data, palette) in _TILE_SPRITE_CONFIG.items():
            self._cache[tile_type] = self._build_surface(data, palette)
        for tid, color in enumerate(TEAM_COLORS):
            self._cache[("miner", tid)] = self._build_surface(
                _MINER_DATA, _miner_palette(color)
            )

    def get_ground(self, x, y):
        return self._cache["ground"][(x * 7 + y * 13) % 4]

    def get_tile(self, tile_type):
        return self._cache.get(tile_type)

    def get_miner(self, team_id):
        return self._cache[("miner", team_id)]
