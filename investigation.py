import pygame
from config import *
from systems.ui_components import (
    Button, draw_text, load_image, draw_evidence_icon,
)
from systems.scoring_system import ScoringSystem


class InvestigationScreen:
    def __init__(self, app):
        self.app = app
        self.level3 = app.case.get("level") == 3
        self.click_collect_mode = (
            app.case.get("investigation_mode") == "click_collect"
        )
        self.background = (
            load_image(app.case["background"], (WIDTH, 540))
            if app.case.get("background")
            else None if app.case.get("art_style") == "vector"
            else load_image("background/room_bg.png", (WIDTH, 540))
        )
        nav_items = [
            ("INTERVIEW", "suspects", 13),
            ("ANALYSIS", "analysis", 13),
            ("EVIDENCE BOARD", "board", 11),
            ("TIMELINE", "timeline", 13),
            ("ACCUSATION", "result", 12),
            ("SAVE", "save", 13),
            ("HINT", "hint", 13),
            ("MAIN MENU", "menu", 12),
            ("INSTRUCTIONS", "instructions", 11),
        ]
        if self.click_collect_mode:
            nav_items.insert(5, ("INVENTORY", "inventory", 12))
        gap = 8
        button_width = min(
            142,
            (WIDTH - 24 - gap * (len(nav_items) - 1)) // len(nav_items),
        )
        spacing = button_width + gap
        start_x = (WIDTH - spacing * len(nav_items) + gap) // 2
        self.nav_buttons = [
            Button((start_x + index * spacing, 655, button_width, 46), label, action,
                   font_size=font_size)
            for index, (label, action, font_size) in enumerate(nav_items)
        ]
        self.location_buttons = (
            [
                Button((WIDTH - 350, 16, 160, 40), "CLASSROOM", "classroom",
                       font_size=15),
                Button((WIDTH - 180, 16, 160, 40), "LIBRARY", "library",
                       font_size=15),
            ]
            if self.level3 else []
        )
        self.selected_clue = None
        self.popup_open = False
        self.collect_button = Button((830, 520, 240, 52), "COLLECT EVIDENCE",
                                     "collect", font_size=17)
        self.close_popup_button = Button((560, 520, 180, 52), "CLOSE",
                                         "close_popup", font_size=17)
        self.scanner_rect = pygame.Rect(WIDTH // 2 - 60, 35, 120, 82)
        self.scanner_dragging = False
        self.drag_offset = (0, 0)
        self.scanner_state = "idle"
        self.scanner_feedback_timer = 0
        self.clue_images = {}
        for hotspot in app.case["hotspots"]:
            clue = next(c for c in app.case["clues"]
                        if c["id"] == hotspot["clue_id"])
            width, height = hotspot["rect"][2:4]
            self.clue_images[clue["id"]] = load_image(
                clue["image"], (max(12, width - 18), max(12, height - 18))
            )
        if self.level3:
            self.backgrounds = {
                location: load_image(
                    app.case["locations"][location]["background"], (WIDTH, 540)
                )
                for location in ("classroom", "library")
            }
            self.background = self.backgrounds.get(app.state.current_location)

    def active_hotspots(self):
        return [
            hotspot for hotspot in self.app.case["hotspots"]
            if not self.level3 or hotspot.get("location") == self.app.state.current_location
        ]

    def get_hotspot_rect(self, hotspot):
        rect = pygame.Rect(hotspot["rect"])
        rect.x = max(0, min(WIDTH - rect.width, rect.x))
        rect.y = max(0, min(530 - rect.height, rect.y))
        return rect

    def inventory_card_rects(self):
        rects = {}
        visible = [
            clue for clue in self.app.case["clues"]
            if clue["id"] in self.app.state.discovered_clues
        ]
        for index, clue in enumerate(visible):
            column = index % 3
            row = index // 3
            rects[clue["id"]] = pygame.Rect(
                20 + column * 150, 574 + row * 35, 142, 32
            )
        return rects

    def hotspot_at(self, point):
        return next(
            (hotspot for hotspot in self.active_hotspots()
             if self.get_hotspot_rect(hotspot).collidepoint(point)),
            None,
        )

    def handle_clue_popup_event(self, event):
        action = self.close_popup_button.handle_event(event)
        if action:
            self.popup_open = False
            self.app.play_sound("click.wav")
            return

        action = self.collect_button.handle_event(event)
        if action:
            clue_id = self.selected_clue["id"]
            if clue_id in self.app.state.discovered_clues:
                self.app.show_message("This evidence is already in your inventory.")
                self.app.play_sound("click.wav")
            else:
                self.app.state.discovered_clues.add(clue_id)
                ScoringSystem.award(self.app.state, "clue")
                self.app.play_sound("mystery.mp3")
                self.app.show_message(
                    f"Collected {self.selected_clue['name']} (+10 points)."
                )
                self.popup_open = False

    def handle_click_collect_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        for hotspot in self.active_hotspots():
            if self.get_hotspot_rect(hotspot).collidepoint(event.pos):
                self.selected_clue = next(
                    clue for clue in self.app.case["clues"]
                    if clue["id"] == hotspot["clue_id"]
                )
                self.popup_open = True
                self.app.play_sound("click.wav")
                return

        for clue_id, rect in self.inventory_card_rects().items():
            if rect.collidepoint(event.pos):
                self.selected_clue = next(
                    clue for clue in self.app.case["clues"]
                    if clue["id"] == clue_id
                )
                self.popup_open = True
                self.app.play_sound("click.wav")
                return

    def handle_event(self, event):
        if self.click_collect_mode and self.popup_open:
            self.handle_clue_popup_event(event)
            return

        for button in self.location_buttons:
            action = button.handle_event(event)
            if action:
                self.app.state.current_location = action
                self.background = self.backgrounds[action]
                self.popup_open = False
                self.selected_clue = None
                self.app.play_sound("click.wav")
                return

        for button in self.nav_buttons:
            action = button.handle_event(event)
            if action:
                self.app.play_sound("click.wav")
                if action == "save":
                    if self.app.save():
                        self.app.show_message("Game saved.")
                    else:
                        self.app.show_message("Could not save the game.")
                elif action == "hint":
                    undiscovered = [
                        hotspot for hotspot in self.active_hotspots()
                        if hotspot["clue_id"] not in self.app.state.discovered_clues
                    ]
                    if undiscovered:
                        hotspot = undiscovered[0]
                        clue = next(
                            c for c in self.app.case["clues"]
                            if c["id"] == hotspot["clue_id"]
                        )
                        self.app.state.hints_used += 1
                        self.app.state.score = max(
                            0, self.app.state.score - 5)
                        self.app.show_message(
                            f"Hint: look near {hotspot['name']} "
                            f"- {clue['location']} (-5 points).",
                            duration=300,
                        )
                        self.app.play_sound("clue.wav")
                    else:
                        self.app.show_message(
                            "All evidence in this location has been found.")
                else:
                    self.app.set_screen(action)
                return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h:
                for button in self.nav_buttons:
                    if button.action == "hint":
                        undiscovered = [
                            hotspot for hotspot in self.active_hotspots()
                            if hotspot["clue_id"] not in self.app.state.discovered_clues
                        ]
                        if undiscovered:
                            hotspot = undiscovered[0]
                            clue = next(
                                c for c in self.app.case["clues"]
                                if c["id"] == hotspot["clue_id"]
                            )
                            self.app.state.hints_used += 1
                            self.app.state.score = max(0, self.app.state.score - 5)
                            self.app.show_message(
                                f"Hint: look near {hotspot['name']} "
                                f"- {clue['location']} (-5 points).",
                                duration=300,
                            )
                            self.app.play_sound("clue.wav")
                        else:
                            self.app.show_message(
                                "All evidence in this location has been found.")
                        return

        if self.click_collect_mode:
            self.handle_click_collect_event(event)
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.scanner_rect.collidepoint(pos):
                self.scanner_dragging = True
                self.drag_offset = (
                    pos[0] - self.scanner_rect.x,
                    pos[1] - self.scanner_rect.y,
                )
                self.scanner_feedback_timer = 0
                self.scanner_state = (
                    "correct" if self.hotspot_at(self.scanner_rect.center)
                    else "wrong"
                )
                return
            for clue_id, rect in self.inventory_card_rects().items():
                if rect.collidepoint(pos):
                    self.selected_clue = next(
                        clue for clue in self.app.case["clues"]
                        if clue["id"] == clue_id
                    )
                    return
        elif event.type == pygame.MOUSEMOTION and self.scanner_dragging:
            self.scanner_rect.x = max(
                0, min(WIDTH - self.scanner_rect.width,
                       event.pos[0] - self.drag_offset[0])
            )
            self.scanner_rect.y = max(
                0, min(530 - self.scanner_rect.height,
                       event.pos[1] - self.drag_offset[1])
            )
            self.scanner_state = (
                "correct" if self.hotspot_at(self.scanner_rect.center)
                else "wrong"
            )
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.scanner_dragging:
                target = self.hotspot_at(self.scanner_rect.center)
                if target:
                    clue_id = target["clue_id"]
                    clue = next(c for c in self.app.case["clues"]
                                if c["id"] == clue_id)
                    self.selected_clue = clue
                    self.scanner_state = "correct"
                    if clue_id not in self.app.state.discovered_clues:
                        self.app.state.discovered_clues.add(clue_id)
                        ScoringSystem.award(self.app.state, "clue")
                        self.app.play_sound("mystery.mp3")
                        self.app.show_message(
                            f"Evidence found: {clue['name']} (+10)")
                    else:
                        self.app.play_sound("click.wav")
                        self.app.show_message(f"Reviewed: {clue['name']}")
                else:
                    self.scanner_state = "wrong"
                    self.app.play_sound("wrong.wav")
                    self.app.state.wrong_attempts += 1
                    self.app.show_message(
                        "No evidence here. Move the search box over a faint clue photo.")
                self.scanner_feedback_timer = 120
                self.scanner_dragging = False

    def update(self):
        if self.scanner_feedback_timer > 0 and not self.scanner_dragging:
            self.scanner_feedback_timer -= 1
            if self.scanner_feedback_timer == 0:
                self.scanner_state = "idle"

    def draw_vector_scene(self, surface):
        scene = self.app.case.get("scene", "clocktower")
        surface.fill((20, 27, 38))
        pygame.draw.rect(surface, (28, 35, 44), (0, 0, WIDTH, 410))
        pygame.draw.rect(surface, (48, 39, 36), (0, 410, WIDTH, 130))

        if scene == "clocktower":
            for x in range(90, WIDTH, 180):
                pygame.draw.rect(surface, (39, 48, 55), (x, 20, 24, 390))
            pygame.draw.circle(surface, (116, 95, 63), (640, 165), 112, 8)
            pygame.draw.circle(surface, (210, 192, 146), (640, 165), 92, 3)
            for i in range(12):
                angle = i * 0.5236
                p1 = (640 + int(78 * pygame.math.Vector2(1, 0).rotate_rad(angle).x),
                      165 + int(78 * pygame.math.Vector2(1, 0).rotate_rad(angle).y))
                p2 = (640 + int(88 * pygame.math.Vector2(1, 0).rotate_rad(angle).x),
                      165 + int(88 * pygame.math.Vector2(1, 0).rotate_rad(angle).y))
                pygame.draw.line(surface, GOLD, p1, p2, 4)
            pygame.draw.line(surface, GOLD, (640, 165), (640, 105), 5)
            pygame.draw.line(surface, GOLD, (640, 165), (690, 180), 4)
            for center, radius in (((360, 370), 62), ((860, 370), 78)):
                draw_evidence_icon(surface, pygame.Rect(center[0] - radius,
                                                         center[1] - radius,
                                                         radius * 2, radius * 2),
                                   "gear", (145, 123, 80))
        elif scene == "greenhouse":
            surface.fill((18, 38, 34))
            pygame.draw.rect(surface, (38, 67, 55), (0, 0, WIDTH, 440))
            for x in range(40, WIDTH, 160):
                pygame.draw.line(surface, (104, 139, 112), (x, 0), (x, 440), 5)
            for y in (95, 210, 325):
                pygame.draw.line(surface, (104, 139, 112), (0, y), (WIDTH, y), 4)
            for x in range(90, WIDTH, 190):
                pygame.draw.rect(surface, (92, 62, 45), (x, 410, 64, 58), border_radius=5)
                for dx, dy, radius in ((20, -35, 28), (43, -53, 25), (55, -26, 22)):
                    pygame.draw.ellipse(surface, (76, 151, 94),
                                        (x + dx - radius, 420 + dy - radius,
                                         radius * 2, radius * 2))
                pygame.draw.line(surface, (127, 170, 104), (x + 34, 400),
                                 (x + 34, 460), 4)
        elif scene == "observatory":
            surface.fill((13, 30, 55))
            for x, y, radius in ((95, 82, 2), (225, 160, 3), (380, 72, 2),
                                 (515, 220, 2), (790, 80, 3), (1000, 170, 2),
                                 (1170, 90, 2), (1100, 300, 3), (300, 300, 2)):
                pygame.draw.circle(surface, (210, 219, 238), (x, y), radius)
            pygame.draw.arc(surface, (66, 122, 161), (260, -190, 760, 680),
                            0, 3.1416, 8)
            pygame.draw.ellipse(surface, (30, 54, 80), (130, 365, 1020, 160))
            telescope = [(470, 390), (550, 265), (700, 300), (625, 425)]
            pygame.draw.polygon(surface, (117, 129, 158), telescope)
            pygame.draw.polygon(surface, (188, 198, 218), telescope, 4)
            pygame.draw.line(surface, (129, 140, 164), (560, 390), (520, 510), 8)
            pygame.draw.line(surface, (129, 140, 164), (600, 400), (650, 510), 8)
            pygame.draw.circle(surface, (131, 173, 224), (955, 135), 32, 3)
        elif scene == "radio_station":
            surface.fill((31, 24, 44))
            for x in range(35, WIDTH, 100):
                pygame.draw.rect(surface, (48, 39, 63), (x, 35, 72, 280), border_radius=8)
                for y in range(55, 295, 36):
                    pygame.draw.line(surface, (76, 62, 93), (x + 12, y),
                                     (x + 60, y), 3)
            pygame.draw.rect(surface, (89, 61, 58), (140, 365, 1000, 105), border_radius=12)
            pygame.draw.rect(surface, (32, 36, 54), (260, 320, 740, 90), border_radius=10)
            for x in range(300, 975, 48):
                pygame.draw.circle(surface, (94, 197, 165), (x, 355), 7)
                pygame.draw.line(surface, GOLD, (x, 375), (x, 395), 3)
            pygame.draw.line(surface, (200, 190, 171), (1050, 230), (1050, 360), 6)
            pygame.draw.ellipse(surface, (200, 190, 171), (1030, 215, 40, 62), 5)
            pygame.draw.line(surface, (200, 190, 171), (1050, 360), (1015, 400), 5)
        elif scene == "museum_gallery":
            surface.fill((31, 43, 62))
            pygame.draw.rect(surface, (49, 66, 91), (0, 0, WIDTH, 410))
            pygame.draw.rect(surface, (96, 103, 116), (0, 410, WIDTH, 130))
            pygame.draw.line(surface, (113, 143, 166), (0, 395), (WIDTH, 395), 8)
            for x in (100, 430, 850, 1160):
                pygame.draw.rect(surface, (72, 91, 115), (x, 65, 34, 340))
                pygame.draw.rect(surface, (104, 127, 153), (x - 12, 380, 58, 24))
            for x, color in ((230, (73, 149, 166)), (630, (106, 129, 188)),
                             (1010, (192, 154, 95))):
                frame = pygame.Rect(x - 70, 105, 140, 180)
                pygame.draw.rect(surface, GOLD, frame, border_radius=5)
                pygame.draw.rect(surface, (34, 48, 69), frame.inflate(-12, -12))
                pygame.draw.circle(surface, color, (x, 185), 35)
                pygame.draw.line(surface, color, (x - 40, 245), (x + 40, 145), 5)
            pygame.draw.rect(surface, (112, 132, 151), (560, 330, 160, 92),
                             border_radius=10)
            pygame.draw.rect(surface, (177, 206, 214), (585, 280, 110, 56),
                             border_radius=12)
            pygame.draw.ellipse(surface, (113, 221, 214), (617, 292, 46, 34))
            pygame.draw.rect(surface, (171, 197, 212), (535, 418, 210, 14))
        elif scene == "harbor_dawn":
            surface.fill((99, 174, 193))
            pygame.draw.circle(surface, (255, 218, 145), (1030, 125), 54)
            pygame.draw.rect(surface, (70, 145, 171), (0, 270, WIDTH, 210))
            for y in range(300, 450, 34):
                pygame.draw.line(surface, (137, 209, 214), (0, y),
                                 (WIDTH, y), 3)
            pygame.draw.rect(surface, (57, 78, 91), (0, 455, WIDTH, 85))
            pygame.draw.rect(surface, (78, 91, 103), (95, 385, 750, 54))
            for x in range(140, 820, 130):
                pygame.draw.rect(surface, (54, 72, 83), (x, 438, 22, 102))
            pygame.draw.rect(surface, (239, 233, 209), (930, 120, 72, 280))
            pygame.draw.polygon(surface, (213, 106, 87),
                                [(910, 120), (966, 72), (1022, 120)])
            pygame.draw.rect(surface, (241, 220, 159), (950, 195, 32, 50))
            pygame.draw.polygon(surface, (243, 206, 128),
                                [(950, 195), (820, 245), (950, 245)])
            pygame.draw.polygon(surface, (41, 58, 71),
                                [(350, 370), (560, 370), (520, 425), (390, 425)])
            pygame.draw.line(surface, (222, 231, 231), (455, 315), (455, 365), 5)
            pygame.draw.polygon(surface, (235, 239, 232),
                                [(455, 315), (455, 360), (505, 352)])
        elif scene == "theatre_stage":
            surface.fill((23, 28, 48))
            pygame.draw.rect(surface, (56, 32, 61), (0, 0, WIDTH, 430))
            pygame.draw.rect(surface, (120, 45, 70), (0, 0, 160, 430))
            pygame.draw.rect(surface, (120, 45, 70), (1120, 0, 160, 430))
            for x in range(0, WIDTH + 1, 80):
                pygame.draw.arc(surface, (160, 70, 91), (x - 80, -110, 160, 200),
                                0, 3.14, 8)
            pygame.draw.polygon(surface, (103, 113, 144),
                                [(380, 80), (900, 80), (690, 415), (590, 415)])
            pygame.draw.rect(surface, (111, 71, 79), (130, 410, 1020, 80))
            pygame.draw.rect(surface, (73, 47, 60), (0, 490, WIDTH, 50))
            for x in range(70, WIDTH, 150):
                pygame.draw.ellipse(surface, (44, 49, 70), (x, 470, 100, 38))
            pygame.draw.ellipse(surface, (214, 204, 174), (610, 245, 60, 82), 5)
            pygame.draw.arc(surface, (214, 204, 174), (615, 265, 22, 34),
                            3.14, 6.28, 4)
            pygame.draw.arc(surface, (214, 204, 174), (643, 265, 22, 34),
                            3.14, 6.28, 4)

    def draw(self, surface):
        surface.fill(NAVY)
        if self.level3:
            self.background = self.backgrounds.get(self.app.state.current_location)
        if self.background:
            surface.blit(self.background, (0, 0))
        elif self.app.case.get("art_style") == "vector":
            self.draw_vector_scene(surface)
        else:
            surface.fill((48, 55, 68), (0, 0, WIDTH, 540))
        # Dim lower inventory strip and navigation area.
        pygame.draw.rect(surface, NAVY, (0, 540, WIDTH, 180))

        if self.click_collect_mode:
            for hotspot in self.active_hotspots():
                rect = self.get_hotspot_rect(hotspot)
                clue_id = hotspot["clue_id"]
                discovered = clue_id in self.app.state.discovered_clues
                marker = GREEN if discovered else GOLD
                center = rect.center
                pygame.draw.circle(surface, (13, 20, 34), center, 15)
                pygame.draw.circle(surface, marker, center, 13, 3)
                draw_text(surface, "E", center, 13, marker, True, center=True)
                if discovered:
                    pygame.draw.rect(surface, GREEN, rect, 2, border_radius=5)
        else:
            for hotspot in self.active_hotspots():
                rect = self.get_hotspot_rect(hotspot)
                clue_id = hotspot["clue_id"]
                found = clue_id in self.app.state.discovered_clues
                scanner_preview = (
                    self.scanner_dragging
                    and rect.collidepoint(self.scanner_rect.center)
                )
                if found or scanner_preview:
                    image = self.clue_images.get(clue_id)
                    if image:
                        image.set_alpha(230 if found else 200)
                        surface.blit(image, (rect.x + 9, rect.y + 9))
                    else:
                        clue = next(c for c in self.app.case["clues"]
                                    if c["id"] == clue_id)
                        draw_evidence_icon(
                            surface, rect.inflate(-24, -24),
                            clue.get("icon", clue.get("type", "clue"))
                        )
                if found:
                    pygame.draw.rect(surface, GREEN, rect, 2, border_radius=6)

        if not self.click_collect_mode:
            scanner_color = {
                "idle": GOLD,
                "correct": GREEN,
                "wrong": RED,
            }[self.scanner_state]
            pygame.draw.rect(surface, scanner_color, self.scanner_rect, 5, border_radius=8)
            draw_text(surface, "SEARCH", self.scanner_rect.center, 15,
                      scanner_color, True, center=True)

        location_name = self.app.case.get("location_name", "INVESTIGATION ROOM")
        if self.level3:
            location_name = self.app.case["locations"][
                self.app.state.current_location
            ]["name"]
        draw_text(surface, location_name.upper(), (20, 548), 22, GOLD, True)
        draw_text(surface,
                  f"Score {self.app.state.score}  |  Clues {len(self.app.state.discovered_clues)}/6",
                  (300, 550), 18, WHITE)
        instruction = (
            "Click an evidence marker to inspect and collect it."
            if self.click_collect_mode
            else "Drag SEARCH over a hidden clue location, then release."
        )
        draw_text(surface, instruction, (600, 550), 15, MUTED)

        for clue_id, card in self.inventory_card_rects().items():
            clue = next(c for c in self.app.case["clues"] if c["id"] == clue_id)
            pygame.draw.rect(surface, PANEL_LIGHT, card, border_radius=6)
            pygame.draw.rect(surface, GREEN if clue_id in self.app.state.discovered_clues
                             else GOLD, card, 2, border_radius=6)
            image = load_image(clue["image"], (25, 25))
            if image:
                surface.blit(image, (card.x + 4, card.y + 3))
            else:
                draw_evidence_icon(surface,
                                   pygame.Rect(card.x + 4, card.y + 4, 24, 24),
                                   clue.get("icon", clue.get("type", "clue")))
            draw_text(surface, clue["name"], (card.x + 34, card.y + 9),
                      11, WHITE, True, max_width=102)

        if self.selected_clue:
            panel = pygame.Rect(735, 540, 525, 112)
            pygame.draw.rect(surface, PANEL, panel, border_radius=8)
            pygame.draw.rect(surface, GOLD, panel, 2, border_radius=8)
            draw_text(surface, self.selected_clue["name"], (750, 548), 18, GOLD, True)
            draw_text(surface, self.selected_clue["description"], (750, 575), 14,
                      WHITE, max_width=490)
        for button in self.nav_buttons:
            button.draw(surface)
        for button in self.location_buttons:
            button.draw(surface)
        progress = (
            len(self.app.state.discovered_clues) / len(self.app.case["clues"])
            if self.app.case["clues"] else 0
        )
        pygame.draw.rect(surface, PANEL, (845, 68, 340, 14), border_radius=7)
        pygame.draw.rect(
            surface, GREEN, (845, 68, int(340 * progress), 14), border_radius=7
        )
        draw_text(surface, f"INVESTIGATION {int(progress * 100)}%",
                  (845, 88), 12, WHITE, True)
        if self.app.last_message:
            pygame.draw.rect(surface, (20, 26, 38), (20, 510, 690, 34), border_radius=6)
            color = GREEN if "Evidence found" in self.app.last_message else GOLD
            if "No evidence" in self.app.last_message:
                color = RED
            draw_text(surface, self.app.last_message, (32, 518), 15, color, True,
                      max_width=665)
        if self.click_collect_mode and self.popup_open and self.selected_clue:
            self.draw_clue_popup(surface)

    def draw_clue_popup(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((3, 5, 10, 205))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(200, 105, 880, 500)
        pygame.draw.rect(surface, PANEL, panel, border_radius=14)
        pygame.draw.rect(surface, GOLD, panel, 3, border_radius=14)
        clue = self.selected_clue
        draw_text(surface, "EVIDENCE FOUND", (panel.x + 28, panel.y + 22),
                  15, GOLD, True)
        draw_text(surface, clue["name"], (panel.x + 28, panel.y + 50),
                  29, WHITE, True)

        image_rect = pygame.Rect(panel.x + 28, panel.y + 115, 210, 210)
        pygame.draw.rect(surface, (17, 23, 34), image_rect, border_radius=10)
        pygame.draw.rect(surface, GOLD, image_rect, 2, border_radius=10)
        image = load_image(clue.get("image"), (180, 180))
        if image:
            surface.blit(image, image.get_rect(center=image_rect.center))
        else:
            draw_evidence_icon(surface, image_rect.inflate(-40, -40),
                               clue.get("icon", clue.get("type", "clue")))

        text_x = panel.x + 265
        text_width = 580
        draw_text(surface, "DESCRIPTION", (text_x, panel.y + 115),
                  14, GOLD, True)
        draw_text(surface, clue["description"], (text_x, panel.y + 140),
                  17, WHITE, max_width=text_width)
        draw_text(surface, "WHY IT MATTERS", (text_x, panel.y + 220),
                  14, GOLD, True)
        draw_text(surface, clue.get("analysis", clue.get("explanation", "")),
                  (text_x, panel.y + 245), 16, WHITE, max_width=text_width)
        draw_text(surface, f"Location: {clue.get('location', 'Hotel Room 302')}",
                  (text_x, panel.y + 335), 14, MUTED)
        draw_text(surface, f"Importance: {clue.get('importance', 'Important')}",
                  (text_x, panel.y + 360), 14, MUTED)

        if clue["id"] in self.app.state.discovered_clues:
            self.collect_button.text = "ALREADY COLLECTED"
        else:
            self.collect_button.text = "COLLECT EVIDENCE"
        self.close_popup_button.draw(surface)
        self.collect_button.draw(surface)
