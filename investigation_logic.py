class InvestigationLogic:
    @staticmethod
    def contradiction_for(case, suspect_id, clue_id, statement_id):
        for rule in case.get("contradictions", []):
            if (rule["suspect_id"] == suspect_id and
                    rule["clue_id"] == clue_id and
                    rule["statement_id"] == statement_id):
                return rule
        return None
