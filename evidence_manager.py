class EvidenceManager:
    @staticmethod
    def connection_key(a, b):
        return "|".join(sorted((a, b)))

    @staticmethod
    def is_correct(case, a, b):
        key = EvidenceManager.connection_key(a, b)
        for rule in case.get("correct_connections", []):
            if EvidenceManager.connection_key(rule["a"], rule["b"]) == key:
                return rule
        return None
