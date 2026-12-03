import json
import os
import sys
from pathlib import Path


class SaveManager:
    def __init__(self, basePath: str = "gameSaves/") -> None:
        self.path: Path = self._resource_path(basePath)
        self.path.mkdir(exist_ok=True)

    def save(self, data: dict, name: str) -> None:
        try:
            os.mkdir(self.path / name)
        except FileExistsError:
            pass
        with open(self.path / name / "save.json", "w") as file:
            json.dump(data, file)

    def load(self, name: str) -> dict:
        return json.loads((self.path / name / "save.json").read_text())

    def save_mics(self, data: dict[str, object]) -> None:
        file_path: Path = self.path / "mics.json"

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def load_mics(self) -> dict[str, object]:
        file_path: Path = self.path / "mics.json"
        try:
            with file_path.open("r") as file:
                return json.load(file)
        except FileNotFoundError:
            print("mics.json not found")
            return {}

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
