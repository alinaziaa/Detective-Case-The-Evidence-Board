import json
from pathlib import Path


class CaseManager:
    def __init__(self, cases_path):
        self.cases_path = Path(cases_path)
        self.cases = {}
        self.load()

    def load(self):
        case_files = (
            self.cases_path,
            self.cases_path.with_name("additional_cases.json"),
        )
        cases = {}
        for path in case_files:
            try:
                with path.open("r", encoding="utf-8") as file:
                    data = json.load(file)
            except FileNotFoundError as exc:
                if path == self.cases_path:
                    print(f"Could not load case data: {exc}")
                    self.cases = {}
                    return
                continue
            except (json.JSONDecodeError, OSError) as exc:
                print(f"Could not load case data: {exc}")
                self.cases = {}
                return
            cases.update(
                (case["id"], case) for case in data.get("cases", [])
            )
        self.cases = cases

    def get_case(self, case_id):
        return self.cases.get(case_id)
