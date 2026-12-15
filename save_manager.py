import json
from pathlib import Path


class SaveManager:
    @staticmethod
    def save(path, state):
        try:
            clean = {
                "current_case": state.current_case,
                "discovered_clues": sorted(state.discovered_clues),
                "interviewed_suspects": sorted(state.interviewed_suspects),
                "challenged_statements": sorted(state.challenged_statements),
                "connections": state.connections,
                "board_positions": state.board_positions,
                "timeline_arrangement": state.timeline_arrangement,
                "contradictions": sorted(state.contradictions),
                "score": state.score,
                "timeline_complete": state.timeline_complete,
                "current_location": state.current_location,
                "unlocked_cases": sorted(state.unlocked_cases),
                "completed_cases": sorted(state.completed_cases),
                "music_volume": state.music_volume,
                "sfx_volume": state.sfx_volume,
                "hints_used": state.hints_used,
                "wrong_attempts": state.wrong_attempts,
            }
            Path(path).write_text(json.dumps(clean, indent=2), encoding="utf-8")
            return True
        except (OSError, TypeError) as exc:
            print(f"Could not save game: {exc}")
            return False

    @staticmethod
    def load(path):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return None
            return data
        except (FileNotFoundError, json.JSONDecodeError, OSError, UnicodeDecodeError):
            return None
