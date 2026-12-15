import pygame
from config import *
from systems.ui_components import Button, draw_text, load_image, draw_avatar
from systems.contradiction_detector import ContradictionDetector
from systems.scoring_system import ScoringSystem


class SuspectsScreen:
    def __init__(self, app):
        self.app = app
        self.selected = app.case["suspects"][0]["id"]
        self.question_id = app.case.get("initial_question_id")
        self.selected_clue = None
        self.detector = ContradictionDetector(app.case)
        self.back = Button((40, 650, 180, 48), "BACK", "back")

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("investigation")
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, suspect in enumerate(self.app.case["suspects"]):
                rect = pygame.Rect(40 + i * 205, 100, 185, 190)
                if rect.collidepoint(event.pos):
                    self.selected = suspect["id"]
                    self.app.state.interviewed_suspects.add(suspect["id"])
                    self.question_id = self.app.case.get("initial_question_id")
                    self.selected_clue = None
                    self.app.play_sound("click.wav")
                    return

            for i, question in enumerate(self.app.case["questions"]):
                rect = pygame.Rect(40, 342 + i * 48, 480, 42)
                if rect.collidepoint(event.pos):
                    self.question_id = question["id"]
                    self.app.play_sound("click.wav")
                    return

            discovered = [c for c in self.app.case["clues"]
                          if c["id"] in self.app.state.discovered_clues]
            for i, clue in enumerate(discovered):
                rect = pygame.Rect(850 + (i % 2) * 195, 330 + (i // 2) * 82,
                                   185, 72)
                if rect.collidepoint(event.pos):
                    self.selected_clue = clue["id"]
                    self.app.play_sound("click.wav")
                    if self.question_id:
                        rule = self.detector.detect(self.selected, clue["id"], self.question_id)
                        if rule:
                            key = rule["id"]
                            if key not in self.app.state.contradictions:
                                self.app.state.contradictions.add(key)
                                self.app.state.challenged_statements.add(
                                    f"{self.selected}:{self.question_id}")
                                ScoringSystem.award(self.app.state, "contradiction")
                                self.app.play_sound("success.wav")
                                self.app.show_message(
                                    "Contradiction found: " + rule["explanation"] + " (+20)")
                            else:
                                self.app.show_message("Contradiction already recorded.")
                        else:
                            self.app.play_sound("wrong.wav")
                            self.app.show_message(
                                "This evidence does not contradict the selected statement.")
                    else:
                        self.app.show_message("Select a question before presenting evidence.")
                    return

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "SUSPECT INTERROGATION", (40, 30), 34, GOLD, True)
        suspect_list = self.app.case["suspects"]
        for i, suspect in enumerate(suspect_list):
            rect = pygame.Rect(40 + i * 205, 100, 185, 190)
            pygame.draw.rect(surface, PANEL, rect, border_radius=8)
            pygame.draw.rect(surface, GOLD if suspect["id"] == self.selected else (90, 96, 108),
                             rect, 2, border_radius=8)
            image = load_image(suspect["image"], (185, 125))
            if image:
                surface.blit(image, (rect.x, rect.y))
            else:
                pygame.draw.rect(surface, PANEL_LIGHT, (rect.x, rect.y, 185, 125))
                draw_avatar(surface, pygame.Rect(rect.x + 36, rect.y + 8, 112, 108),
                            suspect["name"])
            draw_text(surface, suspect["name"], (rect.x + 10, rect.y + 132), 20, WHITE, True)
            draw_text(surface, suspect["occupation"], (rect.x + 10, rect.y + 158),
                      14, MUTED)

        selected = next(s for s in suspect_list if s["id"] == self.selected)
        pygame.draw.rect(surface, PANEL, (40, 310, 760, 320), border_radius=10)
        draw_text(surface, "PROFILE", (560, 320), 17, GOLD, True)
        draw_text(surface, selected["profile"], (560, 350), 15, WHITE,
                  max_width=220)
        draw_text(surface, "MOTIVE", (560, 410), 17, GOLD, True)
        draw_text(surface, selected["motive"], (560, 440), 15, WHITE,
                  max_width=220)
        draw_text(surface, "ALIBI", (560, 500), 17, GOLD, True)
        draw_text(surface, selected["alibi"], (560, 530), 15, WHITE,
                  max_width=220)

        draw_text(surface, "QUESTIONS", (55, 320), 17, GOLD, True)
        for i, question in enumerate(self.app.case["questions"]):
            rect = pygame.Rect(55, 342 + i * 48, 480, 42)
            pygame.draw.rect(surface, PANEL_LIGHT if self.question_id == question["id"] else (38, 44, 58),
                             rect, border_radius=6)
            draw_text(surface, question["text"], (65, rect.y + 10), 14, WHITE,
                      max_width=460)

        pygame.draw.rect(surface, PANEL, (820, 310, 420, 320), border_radius=10)
        draw_text(surface, "PRESENT EVIDENCE", (840, 320), 17, GOLD, True)
        discovered = [c for c in self.app.case["clues"]
                      if c["id"] in self.app.state.discovered_clues]
        if not discovered:
            draw_text(surface, "No evidence discovered yet.", (840, 365), 16, MUTED)
        for i, clue in enumerate(discovered):
            rect = pygame.Rect(840 + (i % 2) * 195, 360 + (i // 2) * 82, 185, 72)
            pygame.draw.rect(surface, PANEL_LIGHT if self.selected_clue == clue["id"] else (38, 44, 58),
                             rect, border_radius=6)
            draw_text(surface, clue["name"], (850, rect.y + 10), 14, WHITE, True,
                      max_width=165)
            draw_text(surface, clue["type"], (850, rect.y + 38), 12, MUTED)

        if self.question_id:
            question = next(q for q in self.app.case["questions"]
                            if q["id"] == self.question_id)
            response = question["responses"][self.selected]
            pygame.draw.rect(surface, (20, 26, 38), (55, 586, 745, 45), border_radius=6)
            draw_text(surface, response, (65, 596), 14, WHITE, True,
                      max_width=725)

        self.back.draw(surface)
        if self.app.last_message:
            draw_text(surface, self.app.last_message, (245, 650), 14, GREEN if "found" in self.app.last_message else GOLD, True,
                      max_width=850)
