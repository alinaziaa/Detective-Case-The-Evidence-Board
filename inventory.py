import pygame

from config import *
from systems.ui_components import Button, draw_text, load_image, draw_evidence_icon


class InventoryScreen:
    def __init__(self, app):
        self.app = app
        self.back = Button((40, 650, 180, 48), "BACK", "back")

    def handle_event(self, event):
        if self.back.handle_event(event):
            self.app.play_sound("click.wav")
            self.app.set_screen("investigation")

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "EVIDENCE INVENTORY", (40, 30), 34, GOLD, True)
        collected = [
            clue for clue in self.app.case["clues"]
            if clue["id"] in self.app.state.discovered_clues
        ]
        draw_text(
            surface,
            f"{len(collected)} / {len(self.app.case['clues'])} clues collected",
            (42, 75), 17, MUTED,
        )

        for index, clue in enumerate(collected):
            column = index % 2
            row = index // 2
            rect = pygame.Rect(40 + column * 610, 120 + row * 165, 580, 140)
            pygame.draw.rect(surface, PANEL, rect, border_radius=10)
            pygame.draw.rect(surface, GOLD, rect, 2, border_radius=10)
            image_rect = pygame.Rect(rect.x + 14, rect.y + 14, 110, 110)
            image = load_image(clue.get("image"), image_rect.size)
            if image:
                surface.blit(image, image_rect)
            else:
                draw_evidence_icon(surface, image_rect.inflate(-20, -20))
            draw_text(surface, clue["name"], (rect.x + 142, rect.y + 14),
                      20, GOLD, True, max_width=420)
            draw_text(surface, clue["description"], (rect.x + 142, rect.y + 48),
                      15, WHITE, max_width=420)
            draw_text(
                surface,
                clue.get("analysis", clue.get("explanation", "")),
                (rect.x + 142, rect.y + 92), 13, MUTED, max_width=420,
            )

        if not collected:
            draw_text(surface, "No evidence collected yet.",
                      (50, 130), 20, WHITE, True)
            draw_text(
                surface,
                f"Search {self.app.case.get('location_name', 'the current case')} "
                "to collect your first clue.",
                (50, 168), 16, MUTED,
            )
        self.back.draw(surface)
