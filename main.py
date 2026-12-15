import json
import sys
import pygame

from config import *
from systems.case_manager import CaseManager
from systems.save_manager import SaveManager
from systems.ui_components import load_image

from screens.menu import MenuScreen
from screens.investigation import InvestigationScreen
from screens.suspects import SuspectsScreen
from screens.evidence_board import EvidenceBoardScreen
from screens.timeline import TimelineScreen
from screens.result import ResultScreen
from screens.evidence_analysis import EvidenceAnalysisScreen
from screens.inventory import InventoryScreen


class GameState:
    def __init__(self):
        self.current_case = "missing_necklace"
        self.discovered_clues = set()
        self.interviewed_suspects = set()
        self.challenged_statements = set()
        self.connections = []
        self.board_positions = {}
        self.timeline_arrangement = []
        self.contradictions = set()
        self.score = 0
        self.timeline_complete = False
        self.current_location = "classroom"
        self.unlocked_cases = {"missing_necklace"}
        self.completed_cases = set()
        self.music_volume = 0.35
        self.sfx_volume = 0.65
        self.hints_used = 0
        self.wrong_attempts = 0


class DetectiveGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.screen = pygame.Surface((WIDTH, HEIGHT)).convert()
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState()
        self.case_manager = CaseManager(ROOT / "cases.json")
        case_ids = self.ordered_case_ids()
        if case_ids and self.state.current_case not in self.case_manager.cases:
            self.state.current_case = case_ids[0]
        self.refresh_case_unlocks()
        self.case = self.case_manager.get_case(self.state.current_case)
        self.current_screen = "menu"
        self.confirm_accusation = None
        self.accusation_result = None
        self.last_message = ""
        self.message_timer = 0
        self.sounds = {}
        self.load_sounds()
        self.create_screens()

    def ordered_case_ids(self):
        return sorted(
            self.case_manager.cases,
            key=lambda case_id: self.case_manager.cases[case_id].get("level", 1),
        )

    def refresh_case_unlocks(self):
        case_ids = self.ordered_case_ids()
        completed_cases = set(self.state.completed_cases) & set(case_ids)
        self.state.completed_cases = completed_cases
        highest_completed = max(
            (index for index, case_id in enumerate(case_ids)
             if case_id in completed_cases),
            default=-1,
        )
        self.state.unlocked_cases = set(case_ids[:highest_completed + 2])

    def next_case_id(self, case_id):
        case_ids = self.ordered_case_ids()
        try:
            index = case_ids.index(case_id)
        except ValueError:
            return None
        return case_ids[index + 1] if index + 1 < len(case_ids) else None

    def load_sounds(self):
        for filename in (
            "click.wav", "clue.wav", "success.wav", "wrong.wav", "mystery.mp3"
        ):
            path = ASSETS / "sound" / filename
            try:
                self.sounds[filename] = pygame.mixer.Sound(str(path))
            except (pygame.error, FileNotFoundError):
                self.sounds[filename] = None
        self.apply_audio_settings()

    def apply_audio_settings(self):
        for sound in self.sounds.values():
            if sound:
                sound.set_volume(self.state.sfx_volume)
        pygame.mixer.music.set_volume(self.state.music_volume)

    def create_screens(self):
        self.screens = {
            "menu": MenuScreen(self),
            "instructions": __import__("screens.instructions", fromlist=["InstructionsScreen"]).InstructionsScreen(self),
            "case_selection": __import__("screens.case_selection", fromlist=["CaseSelectionScreen"]).CaseSelectionScreen(self),
            "investigation": InvestigationScreen(self),
            "suspects": SuspectsScreen(self),
            "board": EvidenceBoardScreen(self),
            "timeline": TimelineScreen(self),
            "result": ResultScreen(self),
            "analysis": EvidenceAnalysisScreen(self),
            "inventory": InventoryScreen(self),
            "settings": __import__("screens.settings", fromlist=["SettingsScreen"]).SettingsScreen(self),
        }

    def set_screen(self, name):
        previous_screen = self.current_screen
        if previous_screen == "board" and name != "board":
            pygame.mixer.music.stop()
        self.current_screen = name
        if name == "board" and previous_screen != "board":
            pygame.mixer.music.load(str(ASSETS / "sound" / "mystery.mp3"))
            pygame.mixer.music.set_volume(0.2)
            pygame.mixer.music.play(-1)
        self.last_message = ""

    def start_case(self, case_id):
        case = self.case_manager.get_case(case_id)
        if not case:
            self.show_message(f"Unknown case: {case_id}")
            return False
        if case_id not in self.state.unlocked_cases:
            self.show_message("Complete the previous level to unlock this case.")
            return False
        unlocked_cases = set(self.state.unlocked_cases)
        completed_cases = set(self.state.completed_cases)
        music_volume = self.state.music_volume
        sfx_volume = self.state.sfx_volume
        hints_used = self.state.hints_used
        wrong_attempts = self.state.wrong_attempts
        self.state = GameState()
        self.state.current_case = case_id
        self.state.unlocked_cases = unlocked_cases
        self.state.completed_cases = completed_cases
        self.state.music_volume = music_volume
        self.state.sfx_volume = sfx_volume
        self.state.hints_used = hints_used
        self.state.wrong_attempts = wrong_attempts
        self.case = case
        self.accusation_result = None
        self.create_screens()
        self.set_screen("investigation")
        return True

    def show_message(self, text, duration=180):
        self.last_message = text
        self.message_timer = duration

    def play_sound(self, name):
        sound = self.sounds.get(name)
        if sound:
            try:
                sound.play()
            except pygame.error:
                pass

    def apply_loaded_state(self, data):
        self.state = GameState()
        self.state.completed_cases = set(data.get("completed_cases", []))
        self.refresh_case_unlocks()
        requested_case = data.get("current_case", "missing_necklace")
        restore_case_progress = (
            self.case_manager.get_case(requested_case) is not None
            and requested_case in self.state.unlocked_cases
        )
        if not restore_case_progress:
            requested_case = next(iter(self.ordered_case_ids()), "missing_necklace")
        self.state.current_case = requested_case
        if restore_case_progress:
            self.state.discovered_clues = set(data.get("discovered_clues", []))
            self.state.interviewed_suspects = set(data.get("interviewed_suspects", []))
            self.state.challenged_statements = set(data.get("challenged_statements", []))
            self.state.connections = data.get("connections", [])
            self.state.board_positions = data.get("board_positions", {})
            self.state.timeline_arrangement = data.get("timeline_arrangement", [])
            self.state.contradictions = set(data.get("contradictions", []))
            self.state.score = int(data.get("score", 0))
            self.state.timeline_complete = bool(data.get("timeline_complete", False))
            self.state.current_location = data.get("current_location", "classroom")
        self.state.music_volume = max(
            0.0, min(1.0, float(data.get("music_volume", 0.35))))
        self.state.sfx_volume = max(
            0.0, min(1.0, float(data.get("sfx_volume", 0.65))))
        self.state.hints_used = int(data.get("hints_used", 0)) if restore_case_progress else 0
        self.state.wrong_attempts = int(data.get("wrong_attempts", 0)) if restore_case_progress else 0
        self.case = self.case_manager.get_case(self.state.current_case)
        self.create_screens()
        self.apply_audio_settings()

    def save(self):
        return SaveManager.save(SAVE_FILE, self.state)

    def viewport(self):
        window_width, window_height = self.window.get_size()
        scale = min(window_width / WIDTH, window_height / HEIGHT)
        width = max(1, round(WIDTH * scale))
        height = max(1, round(HEIGHT * scale))
        return pygame.Rect(
            (window_width - width) // 2,
            (window_height - height) // 2,
            width,
            height,
        )

    def translate_mouse_event(self, event):
        if event.type not in (
            pygame.MOUSEMOTION,
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP,
        ):
            return event

        area = self.viewport()
        if not area.collidepoint(event.pos):
            return None
        scale_x = WIDTH / area.width
        scale_y = HEIGHT / area.height
        attributes = event.dict.copy()
        attributes["pos"] = (
            round((event.pos[0] - area.x) * scale_x),
            round((event.pos[1] - area.y) * scale_y),
        )
        if "rel" in attributes:
            attributes["rel"] = (
                round(event.rel[0] * scale_x),
                round(event.rel[1] * scale_y),
            )
        return pygame.event.Event(event.type, attributes)

    def toggle_fullscreen(self):
        pygame.display.toggle_fullscreen()
        self.window = pygame.display.get_surface()

    def run(self):
        while self.running:
            for raw_event in pygame.event.get():
                if raw_event.type == pygame.QUIT:
                    self.running = False
                elif raw_event.type == pygame.VIDEORESIZE:
                    self.window = pygame.display.set_mode(
                        (raw_event.w, raw_event.h), pygame.RESIZABLE)
                elif raw_event.type == pygame.KEYDOWN:
                    if raw_event.key == pygame.K_F11:
                        self.toggle_fullscreen()
                    elif raw_event.key == pygame.K_ESCAPE:
                        if self.current_screen == "menu":
                            self.running = False
                        else:
                            self.set_screen("menu")
                else:
                    event = self.translate_mouse_event(raw_event)
                    if event:
                        self.screens[self.current_screen].handle_event(event)

            self.screens[self.current_screen].update()
            self.screens[self.current_screen].draw(self.screen)

            if self.message_timer > 0:
                self.message_timer -= 1
            elif not self.last_message:
                pass
            else:
                self.last_message = ""

            self.window.fill(BLACK)
            area = self.viewport()
            frame = (
                self.screen
                if area.size == self.screen.get_size()
                else pygame.transform.smoothscale(self.screen, area.size)
            )
            self.window.blit(frame, area.topleft)
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    DetectiveGame().run()
