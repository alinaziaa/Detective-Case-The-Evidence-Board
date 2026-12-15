import pygame
from config import *
from systems.ui_components import Button, draw_text, load_image, draw_avatar
from systems.scoring_system import ScoringSystem


class ResultScreen:
    def __init__(self, app):
        self.app = app
        self.selected = None
        self.confirmation = False
        self.back = Button((40, 650, 180, 48), "BACK", "back")
        self.submit = Button((1060, 650, 180, 48), "SUBMIT", "submit")
        self.cancel = Button((480, 520, 150, 48), "CANCEL", "cancel")
        self.confirm = Button((650, 520, 150, 48), "CONFIRM", "confirm")
        self.retry = Button((820, 550, 190, 48), "TRY AGAIN", "retry")
        self.continue_button = Button((820, 550, 190, 48), "NEXT LEVEL", "next",
                                      font_size=17)

    def accusable_suspects(self):
        return [
            suspect for suspect in self.app.case["suspects"]
            if suspect.get("accusable", True)
        ]

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("investigation")
            return

        if self.app.accusation_result:
            button = (
                self.continue_button
                if self.app.accusation_result == "correct"
                else self.retry
            )
            action = button.handle_event(event)
            if action == "next":
                self.app.play_sound("click.wav")
                next_case_id = self.app.next_case_id(self.app.state.current_case)
                if next_case_id:
                    self.app.start_case(next_case_id)
                else:
                    self.app.set_screen("case_selection")
            elif action == "retry":
                self.app.play_sound("click.wav")
                self.app.accusation_result = None
                self.confirmation = False
                self.selected = None
            return

        if self.confirmation:
            action = self.cancel.handle_event(event)
            if action:
                self.app.play_sound("click.wav")
                self.confirmation = False
                return
            action = self.confirm.handle_event(event)
            if action:
                correct = self.selected == self.app.case["solution_suspect"]
                if correct:
                    case_id = self.app.state.current_case
                    if case_id not in self.app.state.completed_cases:
                        ScoringSystem.award(self.app.state, "accusation")
                        self.app.state.completed_cases.add(case_id)
                    self.app.refresh_case_unlocks()
                    if self.app.save():
                        self.app.show_message("Case completion saved.")
                    else:
                        self.app.show_message(
                            "Case solved, but progress could not be saved. "
                            "Save before quitting."
                        )
                    self.app.play_sound("success.wav")
                    self.app.accusation_result = "correct"
                else:
                    ScoringSystem.award(self.app.state, "wrong_accusation")
                    self.app.play_sound("wrong.wav")
                    self.app.accusation_result = "incorrect"
                self.confirmation = False
            return

        action = self.submit.handle_event(event)
        if action and self.selected:
            self.app.play_sound("click.wav")
            self.confirmation = True
        elif action:
            self.app.play_sound("click.wav")
            self.app.show_message("Select a suspect before submitting.")

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, suspect in enumerate(self.accusable_suspects()):
                rect = pygame.Rect(55 + i * 395, 110, 360, 210)
                if rect.collidepoint(event.pos):
                    self.selected = suspect["id"]
                    self.app.play_sound("click.wav")

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        level3 = self.app.case.get("level") == 3
        title = self.app.case.get(
            "accusation_prompt",
            "Who is responsible for Ahmed's disappearance?"
            if level3 else "FINAL ACCUSATION",
        )
        draw_text(surface, title, (40, 30), 30, GOLD, True)
        draw_text(surface,
                  f"Evidence: {len(self.app.state.discovered_clues)}/{len(self.app.case['clues'])}",
                  (40, 72), 16, WHITE)
        draw_text(surface, f"Contradictions: {len(self.app.state.contradictions)}",
                  (240, 72), 16, WHITE)
        draw_text(surface, f"Connections: {len(self.app.state.connections)}",
                  (470, 72), 16, WHITE)
        draw_text(surface, f"Timeline: {'complete' if self.app.state.timeline_complete else 'incomplete'}",
                  (680, 72), 16, WHITE)
        draw_text(surface, f"Score: {self.app.state.score}",
                  (930, 72), 16, GOLD, True)

        for i, suspect in enumerate(self.accusable_suspects()):
            rect = pygame.Rect(55 + i * 395, 110, 360, 210)
            pygame.draw.rect(surface, PANEL, rect, border_radius=10)
            border = GREEN if suspect["id"] == self.selected else GOLD
            pygame.draw.rect(surface, border, rect, 3, border_radius=10)
            image = load_image(suspect["image"], (150, 150))
            if image:
                surface.blit(image, (rect.x + 10, rect.y + 20))
            else:
                draw_avatar(surface, pygame.Rect(rect.x + 10, rect.y + 20, 150, 150),
                            suspect["name"])
            draw_text(surface, suspect["name"], (rect.x + 175, rect.y + 25), 24, WHITE, True)
            draw_text(surface, suspect["occupation"], (rect.x + 175, rect.y + 65), 16, GOLD)
            draw_text(surface, suspect["motive"], (rect.x + 175, rect.y + 100),
                      14, MUTED, max_width=165)

        pygame.draw.rect(surface, PANEL, (55, 350, 1170, 220), border_radius=10)
        draw_text(surface, "INVESTIGATION SUMMARY", (75, 365), 20, GOLD, True)
        draw_text(surface,
                  f"Interviewed characters: {len(self.app.state.interviewed_suspects)} / {len(self.app.case['suspects'])}",
                  (75, 405), 16, WHITE)
        draw_text(surface,
                  f"Challenged statements: {len(self.app.state.challenged_statements)}",
                  (75, 435), 16, WHITE)
        draw_text(surface,
                  f"Evidence connections: {len(self.app.state.connections)}",
                  (75, 465), 16, WHITE)
        draw_text(surface,
                  "Choose carefully. Accusation submission requires confirmation.",
                  (75, 505), 15, MUTED)

        if self.confirmation:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 180))
            surface.blit(shade, (0, 0))
            box = pygame.Rect(380, 240, 520, 350)
            pygame.draw.rect(surface, PANEL, box, border_radius=12)
            pygame.draw.rect(surface, GOLD, box, 3, border_radius=12)
            suspect = next(s for s in self.app.case["suspects"] if s["id"] == self.selected)
            draw_text(surface, "CONFIRM ACCUSATION", (640, 280), 26, GOLD, True, center=True)
            draw_text(surface, f"Accuse {suspect['name']}?",
                      (640, 340), 22, WHITE, True, center=True)
            draw_text(surface, "The accusation will be scored.",
                      (640, 390), 16, MUTED, center=True)
            self.cancel.draw(surface)
            self.confirm.draw(surface)
        elif self.app.accusation_result:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 200))
            surface.blit(shade, (0, 0))
            box = pygame.Rect(250, 105, 780, 520)
            pygame.draw.rect(surface, PANEL, box, border_radius=12)
            pygame.draw.rect(surface,
                             GREEN if self.app.accusation_result == "correct" else RED,
                             box, 4, border_radius=12)
            if self.app.accusation_result == "correct":
                culprit = next(
                    suspect for suspect in self.app.case["suspects"]
                    if suspect["id"] == self.app.case["solution_suspect"]
                )
                draw_text(surface, "CASE SOLVED!",
                          (640, 145), 36, GREEN, True, center=True)
                draw_text(surface, f"Culprit: {culprit['name']}",
                          (640, 192), 22, GOLD, True, center=True)
                draw_text(surface, self.app.case["motive"],
                          (640, 230), 16, WHITE, center=True, max_width=700)
                draw_text(surface,
                          self.app.case.get("solution_summary",
                                            "The evidence and contradictions identify the culprit."),
                          (640, 285), 16, WHITE, center=True, max_width=700)
                if level3:
                    draw_text(
                        surface,
                        "Key evidence: messages, CCTV, the hidden note, and the diary "
                        "link Bilal to the meeting; Ahmed's library card and bus ticket "
                        "show he travelled.",
                        (640, 380), 14, WHITE, center=True, max_width=700,
                    )
                next_case_id = self.app.next_case_id(self.app.state.current_case)
                if next_case_id:
                    next_case = self.app.case_manager.get_case(next_case_id)
                    message = f"LEVEL {next_case.get('level')} UNLOCKED!"
                else:
                    message = (
                        f"ALL {len(self.app.case_manager.cases)} CASES SOLVED!"
                    )
                draw_text(surface, message,
                          (640, 450), 19, GREEN, True, center=True)
                draw_text(surface, f"Final Score: {self.app.state.score}",
                          (640, 500), 21, GOLD, True, center=True)
                self.continue_button.text = (
                    "NEXT LEVEL" if next_case_id else "CASE SELECT"
                )
                self.continue_button.draw(surface)
                if self.app.last_message.startswith("Case solved,"):
                    draw_text(surface, self.app.last_message, (640, 605),
                              12, RED, True, max_width=700, center=True)
            else:
                draw_text(surface,
                          "INCORRECT ACCUSATION",
                          (640, 210), 32, RED, True, center=True)
                draw_text(surface,
                          "Review the evidence and your suspect interviews, then try again.",
                          (640, 275), 18, WHITE, center=True, max_width=700)
                draw_text(surface,
                          "Review the board connections and suspect contradictions.",
                          (640, 320), 16, MUTED, center=True)
                draw_text(surface, f"Current score: {self.app.state.score}",
                          (640, 390), 21, GOLD, True, center=True)
                self.retry.draw(surface)
        else:
            self.back.draw(surface)
            self.submit.draw(surface)
