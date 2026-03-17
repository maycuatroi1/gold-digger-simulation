import pygame

from .constants import (
    MAX_TURNS, INITIAL_ENERGY, TEAM_COLORS,
    COLOR_PANEL_BG, COLOR_PANEL_BORDER, COLOR_TEXT, COLOR_TEXT_DIM, COLOR_ACCENT,
    COLOR_BAR_BG, energy_bar_color,
)
class UIPanel:
    _LEGEND_ITEMS = [
        ("Gold", (255, 215, 0)),
        ("Silver", (190, 190, 200)),
        ("Trap", (200, 40, 40)),
        ("Energy", (40, 220, 80)),
    ]

    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self._pad = 12
        self._ix = x + self._pad
        self._iw = width - self._pad * 2
        self._font_title = pygame.font.SysFont("monospace", 22, bold=True)
        self._font_sub = pygame.font.SysFont("monospace", 13)
        self._font_header = pygame.font.SysFont("monospace", 15, bold=True)
        self._font_body = pygame.font.SysFont("monospace", 13)
        self._font_small = pygame.font.SysFont("monospace", 11)

    def draw(self, surface, game, fps):
        self._draw_bg(surface)
        y = self.rect.y + self._pad
        y = self._draw_title(surface, y)
        y = self._draw_sep(surface, y)
        y = self._draw_info(surface, y, game, fps)
        y = self._draw_sep(surface, y)
        for team in game.teams:
            y = self._draw_team(surface, y, team)
            y += 8
        y = self._draw_sep(surface, y)
        y = self._draw_legend(surface, y)
        y = self._draw_sep(surface, y)
        self._draw_controls(surface, y)

    def _draw_bg(self, surface):
        pygame.draw.rect(surface, COLOR_PANEL_BG, self.rect)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, self.rect, 2)

    def _draw_sep(self, surface, y):
        pygame.draw.line(
            surface, COLOR_PANEL_BORDER,
            (self._ix, y + 4), (self._ix + self._iw, y + 4),
        )
        return y + 12

    def _draw_title(self, surface, y):
        title = self._font_title.render("GOLD DIGGER", True, COLOR_ACCENT)
        surface.blit(title, (self._ix, y))
        sub = self._font_sub.render("Strategy Simulation", True, COLOR_TEXT_DIM)
        surface.blit(sub, (self._ix, y + 26))
        return y + 46

    def _draw_info(self, surface, y, game, fps):
        for text in [
            f"Turn: {game.turn} / {MAX_TURNS}",
            f"Resources: {game.game_map.count_resources()}",
            f"Speed: {fps} FPS",
        ]:
            rendered = self._font_body.render(text, True, COLOR_TEXT)
            surface.blit(rendered, (self._ix, y))
            y += 18
        return y + 4

    def _draw_team(self, surface, y, team):
        color = TEAM_COLORS[team.team_id]
        start_y = y

        pygame.draw.circle(surface, color, (self._ix + 6, y + 8), 5)
        name = self._font_header.render(f"TEAM {team.team_id + 1}", True, color)
        surface.blit(name, (self._ix + 18, y))
        score = self._font_header.render(str(team.score), True, COLOR_TEXT)
        surface.blit(score, (self._ix + self._iw - score.get_width(), y))
        y += 24

        for miner in team.miners:
            y = self._draw_miner(surface, y, miner)

        pygame.draw.line(surface, color, (self._ix, start_y), (self._ix, y - 2), 2)
        return y

    def _draw_miner(self, surface, y, miner):
        if miner.is_active():
            label = f"Miner {miner.miner_id + 1}   E: {miner.energy}"
            color = COLOR_TEXT
        else:
            label = f"Miner {miner.miner_id + 1}   DEAD"
            color = (150, 50, 50)

        text = self._font_body.render(label, True, color)
        surface.blit(text, (self._ix + 10, y))
        y += 16

        if miner.is_active():
            self._draw_bar(
                surface, self._ix + 10, y, self._iw - 20, 10,
                miner.energy / INITIAL_ENERGY,
            )
        y += 16
        return y

    def _draw_bar(self, surface, x, y, w, h, ratio):
        pygame.draw.rect(surface, COLOR_BAR_BG, (x, y, w, h))
        fill = int(w * max(0, min(1, ratio)))
        if fill > 0:
            pygame.draw.rect(surface, energy_bar_color(ratio), (x, y, fill, h))
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, (x, y, w, h), 1)

    def _draw_legend(self, surface, y):
        header = self._font_header.render("LEGEND", True, COLOR_TEXT_DIM)
        surface.blit(header, (self._ix, y))
        y += 22
        for i, (name, color) in enumerate(self._LEGEND_ITEMS):
            col = i % 2
            row_y = y + (i // 2) * 20
            lx = self._ix + col * (self._iw // 2)
            pygame.draw.rect(surface, color, (lx, row_y + 1, 10, 10))
            text = self._font_small.render(name, True, COLOR_TEXT)
            surface.blit(text, (lx + 14, row_y))
        return y + 44

    def _draw_controls(self, surface, y):
        for line in ["[R] Restart   [ESC] Quit", "[+/-] Speed   [SPC] Pause"]:
            text = self._font_small.render(line, True, COLOR_TEXT_DIM)
            surface.blit(text, (self._ix, y))
            y += 16
