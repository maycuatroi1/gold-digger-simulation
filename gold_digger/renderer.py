import pygame

from .constants import (
    CELL_SIZE, GRID_W, GRID_H, GRID_PADDING, PANEL_WIDTH, PANEL_GAP,
    WINDOW_W, WINDOW_H, FPS_DEFAULT, INITIAL_ENERGY,
    COLOR_BG, COLOR_GRID_LINE, COLOR_PANEL_BORDER, COLOR_TEXT_DIM,
    TEAM_COLORS, energy_bar_color,
)
from .tile_type import TileType
from .game import Game
from .sprites import SpriteManager
from .ui import UIPanel

_SPRITE_OFFSET = (CELL_SIZE - (CELL_SIZE - 4)) // 2


class _FloatingText:
    __slots__ = ("x", "y", "text", "color", "ttl", "age")

    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.ttl = 18
        self.age = 0

    def tick(self):
        self.age += 1
        self.ttl -= 1
        return self.ttl > 0


class Renderer:
    def __init__(self, game):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("Gold Digger - Strategy Simulation")
        self.clock = pygame.time.Clock()
        self.game = game
        self.sprites = SpriteManager()
        self.panel = UIPanel(
            GRID_PADDING + GRID_W * CELL_SIZE + PANEL_GAP,
            GRID_PADDING,
            PANEL_WIDTH,
            GRID_H * CELL_SIZE,
        )
        self.fps = FPS_DEFAULT
        self.paused = False
        self._floats = []
        self._font_float = pygame.font.SysFont("monospace", 14, bold=True)
        self._font_id = pygame.font.SysFont("monospace", 11, bold=True)
        self._font_over = pygame.font.SysFont("monospace", 32, bold=True)
        self._font_over_sub = pygame.font.SysFont("monospace", 16)

    def _grid_pos(self, gx, gy):
        return GRID_PADDING + gx * CELL_SIZE, GRID_PADDING + gy * CELL_SIZE

    def _draw_grid(self):
        for y in range(GRID_H):
            for x in range(GRID_W):
                sx, sy = self._grid_pos(x, y)
                self.screen.blit(self.sprites.get_ground(x, y), (sx, sy))
                pygame.draw.rect(
                    self.screen, COLOR_GRID_LINE,
                    (sx, sy, CELL_SIZE, CELL_SIZE), 1,
                )
                tile = self.game.game_map.get(x, y)
                if tile != TileType.EMPTY:
                    sprite = self.sprites.get_tile(tile)
                    if sprite:
                        self.screen.blit(
                            sprite, (sx + _SPRITE_OFFSET, sy + _SPRITE_OFFSET)
                        )

    def _draw_miners(self):
        for miner in self.game.all_miners():
            if not miner.is_active():
                continue
            sx, sy = self._grid_pos(miner.x, miner.y)

            shadow = pygame.Surface((CELL_SIZE - 12, 4), pygame.SRCALPHA)
            shadow.fill((0, 0, 0, 60))
            self.screen.blit(shadow, (sx + 6, sy + CELL_SIZE - 8))

            self.screen.blit(
                self.sprites.get_miner(miner.team_id),
                (sx + _SPRITE_OFFSET, sy + _SPRITE_OFFSET),
            )

            cx, cy = sx + CELL_SIZE // 2, sy + CELL_SIZE // 2
            badge = pygame.Surface((12, 14), pygame.SRCALPHA)
            badge.fill((0, 0, 0, 160))
            self.screen.blit(badge, (cx - 6, cy - 7))
            label = self._font_id.render(
                str(miner.miner_id + 1), True, (255, 255, 255)
            )
            self.screen.blit(
                label, (cx - label.get_width() // 2, cy - label.get_height() // 2)
            )

            bar_x, bar_y = sx + 4, sy + CELL_SIZE - 5
            bar_w = CELL_SIZE - 8
            ratio = max(0, miner.energy / INITIAL_ENERGY)
            pygame.draw.rect(self.screen, (20, 20, 30), (bar_x, bar_y, bar_w, 3))
            fill = int(bar_w * ratio)
            if fill > 0:
                pygame.draw.rect(
                    self.screen, energy_bar_color(ratio),
                    (bar_x, bar_y, fill, 3),
                )

    def _collect_events(self):
        for ev in self.game.events:
            sx, sy = self._grid_pos(ev.x, ev.y)
            self._floats.append(
                _FloatingText(sx + CELL_SIZE // 2, sy, ev.text, ev.color)
            )

    def _draw_floats(self):
        alive = []
        for ft in self._floats:
            alpha = int(255 * ft.ttl / 18)
            text = self._font_float.render(ft.text, True, ft.color)
            text.set_alpha(alpha)
            self.screen.blit(
                text,
                (ft.x - text.get_width() // 2, ft.y - ft.age * 2),
            )
            if ft.tick():
                alive.append(ft)
        self._floats = alive

    def _draw_overlay(self):
        if not self.game.finished:
            return
        gw, gh = GRID_W * CELL_SIZE, GRID_H * CELL_SIZE
        overlay = pygame.Surface((gw, gh), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (GRID_PADDING, GRID_PADDING))

        w = self.game.winner
        if w == -1:
            msg, color = "DRAW!", COLOR_TEXT_DIM
        else:
            msg, color = f"TEAM {w + 1} WINS!", TEAM_COLORS[w]

        text = self._font_over.render(msg, True, color)
        cx = GRID_PADDING + gw // 2
        cy = GRID_PADDING + gh // 2 - 30
        self.screen.blit(text, (cx - text.get_width() // 2, cy))

        for i, team in enumerate(self.game.teams):
            st = self._font_over_sub.render(
                f"Team {i + 1}: {team.score} pts", True, TEAM_COLORS[i]
            )
            self.screen.blit(st, (cx - st.get_width() // 2, cy + 44 + i * 24))

        hint = self._font_over_sub.render("[R] Restart", True, COLOR_TEXT_DIM)
        self.screen.blit(hint, (cx - hint.get_width() // 2, cy + 100))

    def _draw(self):
        self.screen.fill(COLOR_BG)
        border = pygame.Rect(
            GRID_PADDING - 2, GRID_PADDING - 2,
            GRID_W * CELL_SIZE + 4, GRID_H * CELL_SIZE + 4,
        )
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, border, 2)
        self._draw_grid()
        self._draw_miners()
        self._draw_floats()
        self._draw_overlay()
        self.panel.draw(self.screen, self.game, self.fps)
        pygame.display.flip()

    def _handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                return False
            if event.key == pygame.K_r:
                self.game = Game()
                self._floats.clear()
            elif event.key == pygame.K_SPACE:
                self.paused = not self.paused
            elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                self.fps = min(self.fps + 2, 30)
            elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                self.fps = max(self.fps - 2, 2)
        return True

    def run(self):
        while self._handle_input():
            if not self.paused and not self.game.finished:
                self.game.step()
                self._collect_events()
            self._draw()
            self.clock.tick(self.fps)
        pygame.quit()
