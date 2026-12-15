import pygame

from config import *
from systems.ui_components import Button, draw_text, load_image


class EvidenceAnalysisScreen:
    def __init__(self, app):
        self.app = app
        self.selected_id = None
        self.back = Button((40, 650, 180, 48), "BACK", "back")

    def clue_cards(self):
        clues = [
            clue for clue in self.app.case["clues"]
            if clue["id"] in self.app.state.discovered_clues
        ]
        return [
            (clue, pygame.Rect(40 + (index % 2) * 275,
                               115 + (index // 2) * 118, 255, 96))
            for index, clue in enumerate(clues)
        ]

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("investigation")
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for clue, rect in self.clue_cards():
                if rect.collidepoint(event.pos):
                    self.selected_id = clue["id"]
                    self.app.play_sound("click.wav")
                    return

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "EVIDENCE ANALYSIS", (40, 30), 34, GOLD, True)
        draw_text(surface,
                  "Review collected clues and what each one tells you.",
                  (42, 72), 16, MUTED)

        cards = self.clue_cards()
        if not cards:
            pygame.draw.rect(surface, PANEL, (40, 115, 520, 160), border_radius=10)
            draw_text(surface, "No evidence collected yet.",
                      (65, 145), 20, WHITE, True)
            draw_text(surface, f"Search {self.app.case['title']} and collect clues first.",
                      (65, 188), 16, MUTED)
        for clue, rect in cards:
            selected = clue["id"] == self.selected_id
            pygame.draw.rect(surface, PANEL_LIGHT if selected else PANEL,
                             rect, border_radius=8)
            pygame.draw.rect(surface, GOLD if selected else (75, 83, 98),
                             rect, 2, border_radius=8)
            image = load_image(clue.get("image"), (66, 66))
            if image:
                surface.blit(image, (rect.x + 10, rect.y + 15))
            draw_text(surface, clue["name"], (rect.x + 88, rect.y + 14),
                      16, WHITE, True, max_width=153)
            draw_text(surface, clue.get("importance", "Evidence"),
                      (rect.x + 88, rect.y + 52), 13, GOLD)

        detail = pygame.Rect(620, 115, 620, 500)
        pygame.draw.rect(surface, PANEL, detail, border_radius=10)
        pygame.draw.rect(surface, GOLD, detail, 2, border_radius=10)
        clue = next((item for item in self.app.case["clues"]
                     if item["id"] == self.selected_id), None)
        if clue and clue["id"] in self.app.state.discovered_clues:
            draw_text(surface, clue["name"], (detail.x + 24, detail.y + 22),
                      26, GOLD, True)
            draw_text(surface, f"Location: {clue.get('location', 'Room 302')}",
                      (detail.x + 24, detail.y + 65), 14, MUTED)
            draw_text(surface, "EVIDENCE", (detail.x + 24, detail.y + 105),
                      14, GOLD, True)
            draw_text(surface, clue["description"], (detail.x + 24, detail.y + 132),
                      17, WHITE, max_width=565)
            draw_text(surface, "ANALYSIS", (detail.x + 24, detail.y + 230),
                      14, GOLD, True)
            draw_text(surface, clue.get("analysis", clue.get("explanation", "")),
                      (detail.x + 24, detail.y + 257), 17, WHITE, max_width=565)
            draw_text(surface, "CASE CONNECTION", (detail.x + 24, detail.y + 370),
                      14, GOLD, True)
            draw_text(surface, clue.get("explanation", ""),
                      (detail.x + 24, detail.y + 397), 16, WHITE, max_width=565)
        else:
            draw_text(surface, "Select a collected clue",
                      (detail.x + 24, detail.y + 24), 22, GOLD, True)
            draw_text(surface,
                      "Important evidence will help distinguish murder from a natural death.",
                      (detail.x + 24, detail.y + 76), 17, WHITE, max_width=560)
            draw_text(surface,
                      f"Collected: {len(self.app.state.discovered_clues)} / {len(self.app.case['clues'])}",
                      (detail.x + 24, detail.y + 140), 17, MUTED)

        self.back.draw(surface)
