import pygame
from config import *
from systems.ui_components import Button, draw_text
from systems.timeline_manager import TimelineManager
from systems.scoring_system import ScoringSystem


class TimelineScreen:
    def __init__(self, app):
        self.app = app
        if not self.app.state.timeline_arrangement:
            self.app.state.timeline_arrangement = [
                event["id"] for event in reversed(app.case["timeline_events"])
            ]
        self.drag_index = None
        self.back = Button((40, 650, 180, 48), "BACK", "back")
        self.check = Button((1060, 650, 180, 48), "CHECK ORDER", "check")

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("investigation")
            return
        action = self.check.handle_event(event)
        if action:
            if TimelineManager.validate(self.app.case, self.app.state.timeline_arrangement):
                if not self.app.state.timeline_complete:
                    self.app.state.timeline_complete = True
                    ScoringSystem.award(self.app.state, "timeline")
                    self.app.play_sound("success.wav")
                    self.app.show_message("Timeline correct (+25).")
                else:
                    self.app.show_message("Timeline remains correct.")
            else:
                self.app.play_sound("wrong.wav")
                self.app.show_message("Incorrect order. Review the event times and try again.")
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in range(len(self.app.state.timeline_arrangement)):
                rect = pygame.Rect(240, 105 + i * 92, 800, 74)
                if rect.collidepoint(event.pos):
                    self.drag_index = i
                    return
        elif event.type == pygame.MOUSEMOTION and self.drag_index is not None:
            target = max(0, min(len(self.app.state.timeline_arrangement) - 1,
                                (event.pos[1] - 105) // 92))
            if target != self.drag_index:
                arrangement = self.app.state.timeline_arrangement
                item = arrangement.pop(self.drag_index)
                arrangement.insert(target, item)
                self.drag_index = target
        elif event.type == pygame.MOUSEBUTTONUP:
            self.drag_index = None

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "RECONSTRUCT THE TIMELINE", (40, 30), 34, GOLD, True)
        draw_text(surface, "Drag each event vertically into chronological order.",
                  (40, 72), 16, WHITE)
        events = {event["id"]: event for event in self.app.case["timeline_events"]}
        for i, event_id in enumerate(self.app.state.timeline_arrangement):
            rect = pygame.Rect(240, 105 + i * 92, 800, 74)
            pygame.draw.rect(surface, PANEL if i != self.drag_index else PANEL_LIGHT,
                             rect, border_radius=8)
            pygame.draw.rect(surface, GOLD, rect, 2, border_radius=8)
            draw_text(surface, str(i + 1), (rect.x + 18, rect.y + 20), 24, GOLD, True)
            draw_text(surface, events[event_id]["text"], (rect.x + 70, rect.y + 23),
                      17, WHITE, True)
        pygame.draw.rect(surface, PANEL, (40, 105, 170, 250), border_radius=8)
        draw_text(surface, "STATUS", (60, 125), 17, GOLD, True)
        draw_text(surface, "Complete" if self.app.state.timeline_complete else "Not complete",
                  (60, 160), 16, GREEN if self.app.state.timeline_complete else MUTED, True)
        draw_text(surface, f"Score: {self.app.state.score}", (60, 210), 16, WHITE)
        self.back.draw(surface)
        self.check.draw(surface)
        if self.app.last_message:
            pygame.draw.rect(surface, (20, 26, 38), (240, 590, 800, 45), border_radius=6)
            draw_text(surface, self.app.last_message, (255, 602), 14,
                      GREEN if "correct" in self.app.last_message.lower() else GOLD, True,
                      max_width=770)
