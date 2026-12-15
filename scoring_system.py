class ScoringSystem:
    VALUES = {
        "clue": 10,
        "connection": 15,
        "contradiction": 20,
        "timeline": 25,
        "accusation": 50,
        "wrong_connection": -5,
        "wrong_accusation": -10,
    }

    @staticmethod
    def award(state, action):
        state.score += ScoringSystem.VALUES.get(action, 0)
