import pygame

from config import *
from systems.ui_components import Button, draw_text


class SettingsScreen:
    def __init__(self, app):
        self.app = app
        self.back = Button((40, 650, 180, 48), "BACK", "back")
        self.music_down = Button((360, 210, 48, 48), "-", "music_down")
        self.music_up = Button((620, 210, 48, 48), "+", "music_up")
        self.sfx_down = Button((360, 290, 48, 48), "-", "sfx_down")
        self.sfx_up = Button((620, 290, 48, 48), "+", "sfx_up")
        self.fullscreen = Button((360, 370, 308, 48), "TOGGLE FULLSCREEN", "fullscreen")

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("menu")
            return

        for button in (
            self.music_down, self.music_up, self.sfx_down,
            self.sfx_up, self.fullscreen,
        ):
            action = button.handle_event(event)
            if not action:
                continue
            if action == "music_down":
                self.app.state.music_volume = max(
                    0.0, self.app.state.music_volume - 0.1)
            elif action == "music_up":
                self.app.state.music_volume = min(
                    1.0, self.app.state.music_volume + 0.1)
            elif action == "sfx_down":
                self.app.state.sfx_volume = max(
                    0.0, self.app.state.sfx_volume - 0.1)
            elif action == "sfx_up":
                self.app.state.sfx_volume = min(
                    1.0, self.app.state.sfx_volume + 0.1)
            elif action == "fullscreen":
                self.app.toggle_fullscreen()
            self.app.apply_audio_settings()
            self.app.play_sound("click.wav")
            self.app.save()
            return

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "SETTINGS", (50, 38), 38, GOLD, True)
        draw_text(surface, "Audio and display preferences",
                  (50, 82), 16, MUTED)

        pygame.draw.rect(surface, PANEL, (300, 170, 680, 300),
                         border_radius=12)
        pygame.draw.rect(surface, GOLD, (300, 170, 680, 300),
                         2, border_radius=12)

        draw_text(surface, "MUSIC", (330, 220), 20, WHITE, True)
        draw_text(surface, f"{round(self.app.state.music_volume * 100)}%",
                  (500, 220), 20, GOLD, True)
        self.music_down.draw(surface)
        self.music_up.draw(surface)

        draw_text(surface, "SOUND EFFECTS", (330, 300), 20, WHITE, True)
        draw_text(surface, f"{round(self.app.state.sfx_volume * 100)}%",
                  (500, 300), 20, GOLD, True)
        self.sfx_down.draw(surface)
        self.sfx_up.draw(surface)
        self.fullscreen.draw(surface)

        draw_text(surface, "Tip: Press F11 to toggle fullscreen.",
                  (330, 430), 15, MUTED)
        self.back.draw(surface)
