import pygame
from config import *
from systems.ui_components import Button, draw_text


class InstructionsScreen:
    def __init__(self, app):
        self.app = app
        self.back = Button((40, 650, 180, 48), "BACK", "back")

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("menu")

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "HOW TO INVESTIGATE", (50, 38), 38, GOLD, True)
        sections = [
            ("1. Choose a level",
             f"Start with the necklace case. Correct accusations unlock the next level; there are {len(self.app.case_manager.cases)} cases."),
            ("2. Search locations", "Click evidence markers to inspect and collect clues; Level 3 lets you switch between the classroom and library."),
            ("3. Interview suspects", "Choose questions and present discovered evidence."),
            ("4. Build the evidence board", "Drag cards to arrange them; connect evidence to people by dropping or selecting cards."),
            ("5. Resolve contradictions", "Present the matching evidence during interrogation."),
            ("6. Reconstruct the timeline", "Drag events until they form one chronological sequence."),
            ("7. Make an accusation", "Review the evidence and confirm one suspect."),
            ("Controls", "Mouse = interact/drag. H = hint. Esc = return to menu. F11 = fullscreen."),
        ]
        card_width = 575
        card_height = 116
        column_gap = 30
        for index, (heading, body) in enumerate(sections):
            column = index % 2
            row = index // 2
            x = 50 + column * (card_width + column_gap)
            y = 112 + row * 128
            rect = pygame.Rect(x, y, card_width, card_height)
            pygame.draw.rect(surface, PANEL, rect, border_radius=12)
            pygame.draw.rect(surface, PANEL_LIGHT, rect, 1, border_radius=12)
            draw_text(surface, heading, (x + 18, y + 15), 19, GOLD, True)
            draw_text(surface, body, (x + 18, y + 48), 15, WHITE,
                      max_width=card_width - 36)
        self.back.draw(surface)
