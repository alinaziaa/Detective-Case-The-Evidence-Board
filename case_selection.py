import pygame
from config import *
from systems.ui_components import Button, draw_text


class CaseSelectionScreen:
    PAGE_SIZE = 6

    def __init__(self, app):
        self.app = app
        self.case_ids = app.ordered_case_ids()
        self.page = 0
        available_case_ids = [
            case_id for case_id in self.case_ids
            if case_id in app.state.unlocked_cases
            and case_id not in app.state.completed_cases
        ]
        self.selected_case_id = (
            app.state.current_case
            if app.state.current_case in available_case_ids
            else next(
                iter(available_case_ids),
                next(
                    (case_id for case_id in self.case_ids
                     if case_id in app.state.unlocked_cases),
                    None,
                ),
            )
        )
        if self.selected_case_id in self.case_ids:
            self.page = self.case_ids.index(self.selected_case_id) // self.PAGE_SIZE
        self.hovered_case_id = None
        self.previous = Button((855, 24, 145, 44), "PREVIOUS", "previous",
                               font_size=15)
        self.next = Button((1080, 24, 150, 44), "NEXT", "next",
                           font_size=15)
        self.start = Button((930, 610, 285, 54), "START INVESTIGATION",
                            "start", font_size=16)
        self.back = Button((40, 650, 180, 48), "BACK", "back", font_size=18)
        self.update_paging_buttons()

    def card_rect(self, index):
        displayed_count = len(self.displayed_case_ids())
        if displayed_count == 1:
            return pygame.Rect(370, 150, 540, 340)
        if displayed_count <= 3:
            row = 0
            column = index
            row_count = displayed_count
        elif index < 3:
            row = 0
            column = index
            row_count = 3
        else:
            row = 1
            column = index - 3
            row_count = displayed_count - 3
        row_width = row_count * 380 + (row_count - 1) * 20
        left = (WIDTH - row_width) // 2
        return pygame.Rect(left + column * 400, 112 + row * 222, 380, 195)

    def displayed_case_ids(self):
        start = self.page * self.PAGE_SIZE
        return self.case_ids[start:start + self.PAGE_SIZE]

    def update_paging_buttons(self):
        page_count = max(1, (len(self.case_ids) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        self.previous.enabled = self.page > 0
        self.next.enabled = self.page + 1 < page_count

    def change_page(self, direction):
        page_count = max(1, (len(self.case_ids) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        self.page = max(0, min(page_count - 1, self.page + direction))
        displayed = self.displayed_case_ids()
        if self.selected_case_id not in displayed:
            self.selected_case_id = next(
                (case_id for case_id in displayed
                 if case_id in self.app.state.unlocked_cases),
                displayed[0] if displayed else None,
            )
        self.hovered_case_id = None
        self.update_paging_buttons()

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_case_id = next(
                (case_id for index, case_id in enumerate(self.displayed_case_ids())
                 if self.card_rect(index).collidepoint(event.pos)),
                None,
            )
        action = self.previous.handle_event(event)
        if action == "previous":
            self.app.play_sound("click.wav")
            self.change_page(-1)
            return
        action = self.next.handle_event(event)
        if action == "next":
            self.app.play_sound("click.wav")
            self.change_page(1)
            return
        action = self.start.handle_event(event)
        if action and self.selected_case_id:
            self.app.play_sound("click.wav")
            self.app.start_case(self.selected_case_id)
            return

        action = self.back.handle_event(event)
        if action:
            self.app.play_sound("click.wav")
            self.app.set_screen("menu")
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, case_id in enumerate(self.displayed_case_ids()):
                if self.card_rect(index).collidepoint(event.pos):
                    self.selected_case_id = case_id
                    self.app.play_sound("click.wav")
                    if case_id not in self.app.state.unlocked_cases:
                        self.app.show_message(
                            "Complete the previous level to unlock this case."
                        )
                    return

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(NAVY)
        draw_text(surface, "CHOOSE YOUR CASE", (40, 28), 36, GOLD, True)
        available_count = sum(
            case_id in self.app.state.unlocked_cases for case_id in self.case_ids
        )
        draw_text(surface, f"{available_count} of {len(self.case_ids)} levels unlocked.",
                  (42, 72), 17, MUTED)
        page_count = max(1, (len(self.case_ids) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        if page_count > 1:
            draw_text(surface, f"PAGE {self.page + 1} / {page_count}",
                      (1008, 39), 14, WHITE, True, center=True)

        for index, case_id in enumerate(self.displayed_case_ids()):
            case = self.app.case_manager.get_case(case_id)
            rect = self.card_rect(index)
            selected = case_id == self.selected_case_id
            highlighted = selected or case_id == self.hovered_case_id
            unlocked = case_id in self.app.state.unlocked_cases
            completed = case_id in self.app.state.completed_cases
            card_color = PANEL_LIGHT if highlighted else PANEL
            border_color = (
                GREEN if completed else GOLD if unlocked else (74, 82, 98)
            )
            text_color = WHITE if unlocked else MUTED
            pygame.draw.rect(surface, card_color if unlocked else (20, 25, 36),
                             rect, border_radius=10)
            pygame.draw.rect(
                surface,
                border_color if highlighted or unlocked else (54, 60, 72),
                rect, 3 if highlighted else 2, border_radius=10,
            )
            draw_text(surface, f"LEVEL {case.get('level', index + 1)}",
                      (rect.x + 18, rect.y + 14), 13, GOLD, True)
            draw_text(surface, case["title"], (rect.x + 18, rect.y + 38),
                      22, text_color, True, max_width=rect.width - 36)
            draw_text(surface, case.get("difficulty", "Standard"),
                      (rect.x + 18, rect.y + 72), 14, GOLD)
            draw_text(surface, case["description"],
                      (rect.x + 18, rect.y + 98), 15, text_color,
                      max_width=rect.width - 36)
            status = "SOLVED" if completed else "AVAILABLE" if unlocked else "LOCKED"
            status_color = GREEN if completed else GOLD if unlocked else MUTED
            draw_text(surface, status, (rect.x + 18, rect.bottom - 25),
                      12, status_color, True)

        selected_case = self.app.case_manager.get_case(self.selected_case_id)
        if selected_case:
            status = (
                "SOLVED" if self.selected_case_id in self.app.state.completed_cases
                else "AVAILABLE"
                if self.selected_case_id in self.app.state.unlocked_cases
                else "LOCKED"
            )
            draw_text(surface, f"Selected: {selected_case['title']} ({status})",
                      (290, 624), 17, WHITE, True, max_width=580)
        if page_count > 1:
            self.previous.draw(surface)
            self.next.draw(surface)
        self.start.draw(surface)
        self.back.draw(surface)
