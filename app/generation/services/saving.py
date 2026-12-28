from collections.abc import Iterator
from dataclasses import dataclass
from os import linesep
from pathlib import Path
from typing import Self

from loguru import logger
from PySide6.QtCore import QIODevice, QSaveFile

from app.config.constants.main import constants_config
from app.generation.entities.result import GenerationResult
from app.utils.path import (
    get_unique_counter_name_path,
    get_unique_name_path,
    sanitize_filename,
)


@dataclass
class TextFile:
    path: Path
    content: str
    encoding: str

    def write(self) -> None:
        content = self.content.replace("\r\n", "\n")
        data = content.replace("\n", linesep).encode(self.encoding)
        output = QSaveFile(str(self.path))

        if not output.open(QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(output.errorString())

        if output.write(data) != len(data):
            message = output.errorString()
            output.cancelWriting()
            # Committing a cancelled write discards the temporary file.
            output.commit()
            raise OSError(message)

        if not output.commit():
            raise OSError(output.errorString())


@dataclass
class QuestPaths:
    quest: Path
    generation: Path
    resource: Path

    @classmethod
    def create(cls, quest: Path) -> Self:
        return cls(
            quest=quest,
            generation=quest / "generation",
            resource=quest / "resource",
        )

    def create_dirs(self) -> None:
        for path in (self.quest, self.generation, self.resource):
            path.mkdir(parents=True)


class QuestSaver:
    def __init__(
        self,
        save_path: Path,
        quest_prompt: str,
    ) -> None:
        self.save_path = save_path
        self.quest_prompt = quest_prompt
        self.errors: list[Exception] = []
        self.quest_path: Path | None = None

    def save(self, result: GenerationResult) -> list[Exception]:
        self.errors = []
        self.quest_path = None
        try:
            paths = QuestPaths.create(self.create_quest_path(result))
            paths.create_dirs()
        except Exception as e:
            logger.opt(exception=e).error(
                "Failed to create quest directories under {}", self.save_path
            )
            self.errors.append(e)
            return self.errors

        self.quest_path = paths.quest

        for file in self.collect_text_files(result, paths):
            self.save_text_file(file)

        self.save_icon_records(result, paths)

        for file in self.collect_dialog_files(result, paths):
            self.save_text_file(file)

        return self.errors

    def create_quest_path(self, result: GenerationResult) -> Path:
        if result.metadata:
            name = sanitize_filename(
                result.metadata.title,
                constants_config.generation.quest_dir_name_max_length,
            )
            if name:
                return get_unique_name_path(self.save_path / name)

        return get_unique_counter_name_path(self.save_path)

    def collect_text_files(
        self, result: GenerationResult, paths: QuestPaths
    ) -> list[TextFile]:
        generation_encoding = constants_config.generation.generation_encoding
        game_encoding = constants_config.generation.game_encoding

        generation_files = {
            "concept.txt": result.concept,
            "metadata.json": result.metadata_text,
            "icon_prompt.txt": result.icon_prompt,
        }

        resource_files: dict[str, str] = {}
        if quest_data := result.quest_data:
            resource_files = {
                "task.xml": quest_data.task,
                "storyline_info.xml": quest_data.article,
                "info.xml": quest_data.infoportions,
            }

        return [
            TextFile(
                paths.quest / "prompt.txt", self.quest_prompt, generation_encoding
            ),
            *(
                TextFile(paths.generation / name, content, generation_encoding)
                for name, content in generation_files.items()
                if content
            ),
            *(
                TextFile(paths.resource / name, content, game_encoding)
                for name, content in resource_files.items()
            ),
        ]

    def collect_dialog_files(
        self, result: GenerationResult, paths: QuestPaths
    ) -> Iterator[TextFile]:
        generation_encoding = constants_config.generation.generation_encoding
        game_encoding = constants_config.generation.game_encoding

        for dialog in result.dialogs:
            if dialog.json_text:
                yield TextFile(
                    paths.generation / f"{dialog.id}.json",
                    dialog.json_text,
                    generation_encoding,
                )

            resource_files = {
                f"dialogs_{dialog.id}.xml": dialog.gameplay,
                f"string_table_{dialog.id}.xml": dialog.strings,
                f"dialog_start_{dialog.id}.xml": dialog.start_record,
            }
            for name, content in resource_files.items():
                if content:
                    yield TextFile(paths.resource / name, content, game_encoding)

    def save_text_file(self, file: TextFile) -> None:
        try:
            file.write()
        except Exception as e:
            logger.opt(exception=e).error("Failed to write quest file {}", file.path)
            e.add_note(str(file.path))
            self.errors.append(e)

    def save_icon_records(self, result: GenerationResult, paths: QuestPaths) -> None:
        if not result.icon_records:
            return

        for path, icon in (
            (paths.generation / "icon.png", result.icon_records.icon),
            (paths.resource / "icon.png", result.icon_records.icon_game),
        ):
            try:
                icon.save(path)
            except Exception as e:
                logger.opt(exception=e).error("Failed to write quest icon {}", path)
                e.add_note(str(path))
                self.errors.append(e)
