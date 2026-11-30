from pathlib import Path
import sys
import os
import json


class SaveManager:
    def __init__(self, basePath: str = "saves/") -> None:
        self.path = self._resource_path(basePath)
        os.mkdir(self.path)

    def save(self, data: dict, name: str) -> None:
        os.mkdir(self.path + "/" + name)
        with open(self.path + "/" + name + "/save.json", "w") as file:
            json.dump(data, file)

    def load(self, name: str) -> dict:
        with open(self.path + "/" + name + "/save.json", "r") as file:
            return json.load(file)

    def saves(self) -> list[str]:
        return os.listdir(self.path)

    @staticmethod
    def _resource_path(relative_path: str) -> str:
        base_path: str = getattr(sys, "_MEIPASS", Path(__file__).parent.as_posix())
        return str(Path(base_path) / relative_path)
