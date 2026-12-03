from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

from AIgame import game_objects
from AIgame.game_objects.GameObject import SerializedGameObject
from AIgame.script_applyer import ScriptApplyer

if TYPE_CHECKING:
    from pygame.event import Event

    from AIgame.script_applyer import Context


class SerializedGameObjects(TypedDict):
    level: str
    objects: list[SerializedGameObject]


class ObjectDoesNotExistError(Exception):
    def __init__(self, objectId: int) -> None:
        self.objectId: int = objectId
        super().__init__(f"object with ID {objectId} does not exist")


class GameObjectManager:
    def __init__(self, script_context: Context) -> None:
        self._script_context = script_context
        self._script_applyer = ScriptApplyer(script_context)

        self._gameObjects: dict[int, game_objects.GameObject] = {}
        self._inputObjects: dict[int, game_objects.InputObject] = {}
        self._vizObjects: dict[int, game_objects.VizObject] = {}

        self._idCounter: int = 0

    def add(self, gameObject: game_objects.GameObject) -> None:
        self._idCounter += 1
        gameObject.id = self._idCounter

        if isinstance(gameObject, game_objects.InputObject):
            self._inputObjects[self._idCounter] = gameObject
        if isinstance(gameObject, game_objects.VizObject):
            self._vizObjects[self._idCounter] = gameObject

        self._gameObjects[self._idCounter] = gameObject
        self.update_script()

    def add_raw(self, gameObject: game_objects.GameObject) -> None:
        if isinstance(gameObject, game_objects.InputObject):
            self._inputObjects[self._idCounter] = gameObject
        if isinstance(gameObject, game_objects.VizObject):
            self._vizObjects[self._idCounter] = gameObject
        self._gameObjects[gameObject.id] = gameObject

    def update_id(self) -> None:
        maxID: int = max(self._gameObjects.values(), key=lambda g: g.id).id
        self._idCounter = maxID + 1

    def delete(self, id: int) -> None:
        """throws ObjectDoesNotExistError"""
        try:
            if isinstance(self._gameObjects[id], game_objects.InputObject):
                del self._inputObjects[id]
            if isinstance(self._gameObjects[id], game_objects.VizObject):
                del self._vizObjects[id]
            del self._gameObjects[id]

        except KeyError:
            raise ObjectDoesNotExistError(id)

    def get(self, id: int) -> game_objects.GameObject:
        """throws ObjectDoesNotExistError"""
        try:
            return self._gameObjects[id]
        except KeyError:
            raise ObjectDoesNotExistError(id)

    def draw(self) -> None:
        self.update_script()
        for gameObject in self._gameObjects.values():
            gameObject.draw()

    def get_on_pos(self, pos: tuple[int, int]) -> int | None:
        for obj in reversed(self._gameObjects.values()):
            if obj.contains_point(pos):
                return obj.id

    def update_script(self) -> None:
        self._script_applyer.update_script(list(self._inputObjects.values()))
        self._script_applyer.update_script(list(self._vizObjects.values()))

    def process_event(self, events: list[Event]) -> None:
        for obj in self._inputObjects.values():
            obj.process_event(events)

    def serialize(self) -> SerializedGameObjects:
        data: SerializedGameObjects = {
            "level": self._script_context.level_name,
            "objects": [],
        }

        for obj in self._gameObjects.values():
            data["objects"].append(obj.serialize())

        return data
