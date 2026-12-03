from typing import cast

import pygame
from pygame.event import Event

from AIgame import game_objects_manager, levels, saves, script_applyer, widgets
from AIgame.game_objects_manager.game_objects_manager import SerializedGameObjects
from AIgame.menus import AddElementMenu, AddSettings, EditElementMenu, EditSettings


def main() -> None:
    FRAMERATE: float = 60
    clock: pygame.time.Clock = pygame.time.Clock()
    screen: pygame.Surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

    def trigger_tick(args: list[float]) -> None:
        levelManager.tick(tuple(args))
        gameObjects.update_script()

    def on_level_change() -> None:
        data = gameObjects.serialize()
        saveManager.save(dict(data), data["level"])

        sdata = saveManager.load_mics()
        sdata["last_level"] = data["level"]
        saveManager.save_mics(sdata)

        editElementMenu.visible = False
        gameObjects.__init__(scriptContext)

    def load_save(level: str | None = None) -> None:
        print(level)
        if level is None:
            sdata: dict = saveManager.load_mics()
            print(sdata)
            level = str(sdata.get("last_level", ""))

        print(level)

        saves: list[str] = saveManager.saves()
        if level not in saves:
            print("level " + level + " not in saves")
            return

        data: SerializedGameObjects = cast(
            SerializedGameObjects, saveManager.load(level)
        )
        for obj in data["objects"]:
            o = addElementMenu.elements[obj["name"]]()
            o.script = obj["script"]
            o.id = obj["id"]
            gameObjects.add_raw(o)

    saveManager: saves.SaveManager = saves.SaveManager()
    scriptContext: script_applyer.Context = script_applyer.Context()
    levelManager: levels.LevelManager = levels.LevelManager(
        "tutorial1temp", scriptContext, on_level_change
    )

    gameObjects: game_objects_manager.GameObjectManager = (
        game_objects_manager.GameObjectManager(scriptContext)
    )

    menuSettings: AddSettings = AddSettings(
        backgroundColor=(18, 18, 18),  # #121212
        entryBackgroundColor=(18, 18, 18),  # #121212
        hoverEntryBackgroundColor=(50, 50, 50),  # #323232
        borderColor=(211, 211, 211),  # #D3D3D3
        entryBorderColor=(211, 211, 211),  # #D3D3D3
        borderWidth=3,
        entryBorderWidth=3,
        entryPadding=30,
        textPadding=8,
        entrySpacing=0,
    )

    addElementMenu: AddElementMenu = AddElementMenu(
        screen, gameObjects, menuSettings, trigger_tick, scriptContext
    )

    editSettings: EditSettings = EditSettings(
        backgroundColor=pygame.Color(10, 10, 10),
        borderColor=pygame.Color(255, 255, 255),
        editingBorderColor=pygame.Color(255, 255, 255),
        borderWidth=3,
        menuHorizontalPadding=30,
        nameBottomGap=40,
        topPadding=30,
        bottomPadding=30,
        textPadding=8,
        nameSize=30,
    )
    editElementMenu: EditElementMenu = EditElementMenu(
        screen, editSettings, gameObjects
    )

    load_save()

    global_ticks: int = 0
    running: bool = True
    while running:
        global_ticks += 1

        events: list[Event] = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    keys: pygame.key.ScancodeWrapper = pygame.key.get_pressed()
                    ctrl_pressed: bool = keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]
                    if ctrl_pressed:
                        obj: int | None = gameObjects.get_on_pos(event.pos)
                        if obj is not None:
                            editElementMenu.show(
                                gameObjects.get(obj), screen.get_rect().center
                            )
                            continue

                if event.button == 2:
                    addElementMenu.show(event.pos)
            addElementMenu.process_event(event)
            editElementMenu.process_event(event)

        widgets.update(events)
        gameObjects.process_event(events)

        screen.fill((0, 0, 0))

        gameObjects.draw()

        addElementMenu.draw()
        editElementMenu.draw()

        clock.tick(FRAMERATE)
        pygame.display.flip()


if __name__ == "__main__":
    main()
