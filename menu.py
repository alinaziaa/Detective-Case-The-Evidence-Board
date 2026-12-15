import pygame
from pathlib import Path
from config import *
from systems.ui_components import Button, draw_text, load_image
from systems.save_manager import SaveManager


class MenuScreen:
    def __init__(self, app):
        self.app = app
        self.background = load_image("background/menu_bg.png", (WIDTH, HEIGHT))
        self.buttons = []
        self.build_buttons()

    def build_buttons(self):
        y = 245
        labels = [
            ("START GAME", "case_selection"),
            ("INSTRUCTIONS", "instructions"),
            ("CONTINUE GAME", "continue"),
            ("SETTINGS", "settings"),
            ("EXIT", "exit"),
        ]
        for text, action in labels:
            self.buttons.append(
                Button((WIDTH - 390, y, 320, 56), text, action, font_size=19)
            )
            y += 68

    def handle_event(self, event):
        for button in self.buttons:
            action = button.handle_event(event)
            if action:
                self.app.play_sound("click.wav")
                if action == "continue":
                    data = SaveManager.load(SAVE_FILE)
                    if data:
                        self.app.apply_loaded_state(data)
                        self.app.set_screen("investigation")
                        self.app.show_message("Saved investigation restored.")
                    else:
                        self.app.show_message("No valid save file was found.")
                elif action == "exit":
                    self.app.running = False
                else:
                    self.app.set_screen(action)

    def update(self):
        pass

    def draw(self, surface):
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill(NAVY)
            for i in range(12):
                pygame.draw.circle(surface, (22 + i, 28 + i, 42 + i),
                                   (100 + i * 90, 150), 70)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 12, 22, 150))
        surface.blit(overlay, (0, 0))
        draw_text(surface, "DETECTIVE CASE", (70, 130), 54, GOLD, True)
        draw_text(surface, "THE EVIDENCE BOARD", (70, 190), 30, WHITE, True)
        for button in self.buttons:
            button.draw(surface)
        draw_text(
            surface,
            f"Cases solved: {len(self.app.state.completed_cases)}  "
            f"|  Evidence: {len(self.app.state.discovered_clues)}  "
            f"|  Score: {self.app.state.score}",
            (70, HEIGHT - 100),
            15,
            MUTED,
            True,
        )
        if self.app.last_message:
            draw_text(surface, self.app.last_message, (40, HEIGHT - 45), 20, GOLD, True)
