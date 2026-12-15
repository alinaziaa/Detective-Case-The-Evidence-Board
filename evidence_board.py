import pygame
from config import *
from systems.ui_components import (
    Button, draw_text, load_image, draw_avatar, draw_evidence_icon,
)
from systems.evidence_manager import EvidenceManager
from systems.scoring_system import ScoringSystem


class EvidenceBoardScreen:
    def __init__(self, app):
        self.app = app
        self.background = (
            None if app.case.get("art_style") == "vector"
            else load_image("background/board_bg.png", (WIDTH, HEIGHT))
        )
        self.back = Button((40, 650, 180, 48), "BACK", "back")
        self.dragging = None
        self.drag_offset = (0, 0)
        self.drag_start = None
        self.drag_moved = False
        self.drag_origin = None
        self.drag_size = (140, 105)
        self.selected_card = None

    def card_rects(self):
        rects = []
        clues = [c for c in self.app.case["clues"]
                 if c["id"] in self.app.state.discovered_clues]
        for i, clue in enumerate(clues):
            pos = self.app.state.board_positions.get(clue["id"], (40 + i * 155, 100))
            rects.append(("clue", clue["id"], clue["name"], pygame.Rect(pos[0], pos[1], 140, 105)))
        suspects = self.app.case["suspects"]
        for i, suspect in enumerate(suspects):
            default_y = 430 if self.app.case.get("level") == 3 else 500
            pos = self.app.state.board_positions.get(
                suspect["id"], (40 + i * 155, default_y)
            )
            rects.append(("suspect", suspect["id"], suspect["name"],
                          pygame.Rect(pos[0], pos[1], 140, 125)))
        return rects

    def connect_items(self, first_id, second_id):
        result = EvidenceManager.is_correct(self.app.case, first_id, second_id)
        key = EvidenceManager.connection_key(first_id, second_id)
        existing = any(
            EvidenceManager.connection_key(connection[0], connection[1]) == key
            for connection in self.app.state.connections
        )
        if existing:
            self.app.show_message("This connection is already on the board.")
        elif result:
            self.app.state.connections.append(
                [first_id, second_id, result["explanation"]]
            )
            ScoringSystem.award(self.app.state, "connection")
            self.app.play_sound("clue.wav")
            self.app.show_message(
                "Correct connection: " + result["explanation"] + " (+15)"
            )
        else:
            ScoringSystem.award(self.app.state, "wrong_connection")
            self.app.play_sound("wrong.wav")
            self.app.show_message(
                "Incorrect connection. Evidence does not support this link (-5)."
            )

    def correct_connection_count(self):
        correct_keys = {
            EvidenceManager.connection_key(rule["a"], rule["b"])
            for rule in self.app.case.get("correct_connections", [])
        }
        return sum(
            EvidenceManager.connection_key(connection[0], connection[1]) in correct_keys
            for connection in self.app.state.connections
        )

    def handle_event(self, event):
        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("investigation")
            return

        rects = self.card_rects()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for kind, item_id, name, rect in reversed(rects):
                if rect.collidepoint(event.pos):
                    self.dragging = (kind, item_id)
                    self.drag_offset = (event.pos[0] - rect.x, event.pos[1] - rect.y)
                    self.drag_start = event.pos
                    self.drag_moved = False
                    self.drag_origin = (rect.x, rect.y)
                    self.drag_size = rect.size
                    if self.selected_card is None:
                        self.selected_card = item_id
                        self.app.show_message(
                            "Drag this item onto a suspect, or select another card to connect."
                            if self.app.case.get("level") == 3
                            else "Card selected. Select another card to connect."
                        )
                    elif self.selected_card != item_id:
                        self.connect_items(self.selected_card, item_id)
                        self.selected_card = None
                    else:
                        self.selected_card = None
                    return

            # Right below a connection, a click outside card does not create a link.
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            if self.drag_start and pygame.Vector2(event.pos).distance_to(self.drag_start) > 6:
                self.drag_moved = True
            item_id = self.dragging[1]
            rect = pygame.Rect(event.pos[0] - self.drag_offset[0],
                               event.pos[1] - self.drag_offset[1],
                               self.drag_size[0], self.drag_size[1])
            rect.x = max(20, min(WIDTH - 160, rect.x))
            rect.y = max(20, min(620 - rect.height, rect.y))
            self.app.state.board_positions[item_id] = (rect.x, rect.y)
        elif event.type == pygame.MOUSEBUTTONUP and self.dragging:
            if self.app.case.get("level") == 3 and self.drag_moved:
                dragged_id = self.dragging[1]
                target = next(
                    (
                        (kind, item_id) for kind, item_id, _name, rect
                        in reversed(self.card_rects())
                        if item_id != dragged_id and rect.collidepoint(event.pos)
                    ),
                    None,
                )
                if target:
                    self.connect_items(dragged_id, target[1])
                    self.selected_card = None
                    self.app.state.board_positions[dragged_id] = self.drag_origin
            self.dragging = None
            self.drag_start = None
            self.drag_moved = False
            self.drag_origin = None

        if event.type == pygame.KEYDOWN and event.key == pygame.K_DELETE:
            if self.selected_card:
                kept = [c for c in self.app.state.connections
                        if self.selected_card not in c[:2]]
                if len(kept) != len(self.app.state.connections):
                    self.app.state.connections = kept
                    self.app.show_message("Connections involving the selected card removed.")
                self.selected_card = None

    def update(self):
        pass

    def draw(self, surface):
        if self.background:
            surface.blit(self.background, (0, 0))
        elif self.app.case.get("art_style") == "vector":
            surface.fill((23, 26, 36))
            pygame.draw.rect(surface, (76, 57, 48), (82, 82, 1116, 520),
                             border_radius=18)
            pygame.draw.rect(surface, (157, 125, 86), (105, 105, 1070, 474),
                             5, border_radius=12)
            for x in range(130, 1160, 55):
                for y in range(130, 570, 45):
                    pygame.draw.circle(surface, (166, 135, 95), (x, y), 1)
        else:
            surface.fill((62, 47, 37))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((12, 15, 23, 55))
        surface.blit(overlay, (0, 0))

        draw_text(surface, "EVIDENCE CONNECTION BOARD", (40, 22), 30, GOLD, True)
        instruction = (
            "Drag clues onto characters or select two cards to connect. DELETE removes links."
            if self.app.case.get("level") == 3 else
            "Select two cards to connect. Drag cards to arrange. DELETE removes links."
        )
        draw_text(surface, instruction,
                  (40, 58), 15, WHITE)

        rects = self.card_rects()
        # Draw connections first.
        positions = {}
        for kind, item_id, name, rect in rects:
            positions[item_id] = rect.center
        for a, b, explanation in self.app.state.connections:
            if a in positions and b in positions:
                line_color = GREEN if self.app.case.get("level") == 3 else GOLD
                pygame.draw.line(surface, line_color, positions[a], positions[b], 4)
                pygame.draw.circle(surface, GREEN, positions[a], 6)
                pygame.draw.circle(surface, GREEN, positions[b], 6)

        for kind, item_id, name, rect in rects:
            pygame.draw.rect(surface, PANEL, rect, border_radius=8)
            border = GREEN if item_id == self.selected_card else GOLD
            pygame.draw.rect(surface, border, rect, 3, border_radius=8)
            if kind == "clue":
                clue = next(c for c in self.app.case["clues"] if c["id"] == item_id)
                image = load_image(clue["image"], (55, 55))
                if image:
                    surface.blit(image, (rect.x + 8, rect.y + 8))
                else:
                    draw_evidence_icon(
                        surface, pygame.Rect(rect.x + 8, rect.y + 8, 55, 55),
                        clue.get("icon", clue.get("type", "clue"))
                    )
                draw_text(surface, name, (rect.x + 68, rect.y + 12), 12, WHITE, True,
                          max_width=64)
            else:
                suspect = next(s for s in self.app.case["suspects"] if s["id"] == item_id)
                image = load_image(suspect["image"], (55, 55))
                if image:
                    surface.blit(image, (rect.x + 8, rect.y + 8))
                else:
                    draw_avatar(surface, pygame.Rect(rect.x + 8, rect.y + 8, 55, 55),
                                suspect["name"])
                draw_text(surface, name, (rect.x + 68, rect.y + 12), 14, WHITE, True)
                draw_text(surface, suspect["occupation"],
                          (rect.x + 68, rect.y + 36), 10, GOLD, True,
                          max_width=64)
                profile = suspect["profile"]
                profile = profile if len(profile) <= 48 else profile[:45] + "..."
                draw_text(surface, profile, (rect.x + 8, rect.y + 68),
                          10, MUTED, max_width=124)

            if kind == "clue":
                draw_text(surface, "EVIDENCE", (rect.x + 8, rect.bottom - 24),
                          10, MUTED, True)

        pygame.draw.rect(surface, (15, 20, 30), (840, 560, 400, 70), border_radius=8)
        draw_text(surface, f"Score: {self.app.state.score}",
                  (860, 572), 18, GOLD, True)
        draw_text(surface, f"Correct connections: {len(self.app.state.connections)}",
                  (860, 600), 15, WHITE)
        if self.app.case.get("level") == 3 and self.correct_connection_count() == 6:
            explanation = (
                "The messages, CCTV, hidden note, and diary link Bilal to the "
                "secret meeting. Ahmed's library card and bus ticket show he "
                "left for another city. Bilal lied to hide his involvement."
            )
            pygame.draw.rect(surface, PANEL, (40, 560, 760, 72), border_radius=8)
            pygame.draw.rect(surface, GREEN, (40, 560, 760, 72), 2, border_radius=8)
            draw_text(surface, "EVIDENCE CONNECTED", (54, 568), 14, GREEN, True)
            draw_text(surface, explanation, (54, 590), 13, WHITE, max_width=730)
        self.back.draw(surface)
        if self.app.last_message:
            pygame.draw.rect(surface, (15, 20, 30), (240, 650, 580, 42), border_radius=6)
            message_color = (
                GREEN if "Correct connection" in self.app.last_message
                else RED if "Incorrect connection" in self.app.last_message
                else GOLD
            )
            draw_text(surface, self.app.last_message, (260, 660), 14,
                      message_color, True,
                      max_width=540)
