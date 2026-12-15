class ContradictionDetector:
    def __init__(self, case):
        self.case = case
        self.rules = {rule["id"]: rule for rule in case.get("contradictions", [])}

    def detect(self, suspect_id, clue_id, statement_id):
        for rule in self.rules.values():
            if (rule["suspect_id"] == suspect_id and
                    rule["clue_id"] == clue_id and
                    rule["statement_id"] == statement_id):
                return rule
        return None

    def available(self, suspect_id):
        return [rule for rule in self.rules.values()
                if rule["suspect_id"] == suspect_id]
