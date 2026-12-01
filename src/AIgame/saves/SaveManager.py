from pathlib import Path
import sys
import os
import json


class SaveManager:
    def __init__(self, basePath: str = "gameSaves/") -> None:
        self.path = self._resource_path(basePath)
        self.path.mkdir()

    def save(self, data: dict, name: str) -> None:
        os.mkdir(self.path / name)
        with open(self.path / name / "save.json", "w") as file:
            json.dump(data, file)

    def load(self, name: str) -> dict:
        return json.loads((self.path / name / "save.json").read_text())

    def saves(self) -> list[str]:
        return os.listdir(self.path)

    @staticmethod
    def _resource_path(relative_path: str) -> Path:
        base_path: Path = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
        return base_path / relative_path


if __name__ == "__main__":
    sm = SaveManager()
    print(sm.saves())
    sm.save({1: "test"}, "test1")
    print(sm.saves())
    print(sm.load("test1"))
