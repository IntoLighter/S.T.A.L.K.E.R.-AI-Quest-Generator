from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from pydantic import TypeAdapter, ValidationError
from PySide6.QtCore import QIODevice, QLockFile, QSaveFile

from app.utils.translation import err


class PromptTemplateError(Exception):
    pass


class PromptTemplateRepository:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._adapter = TypeAdapter(dict[str, str])

    def load(self) -> dict[str, str]:
        try:
            return self._adapter.validate_json(self._path.read_bytes(), strict=True)
        except FileNotFoundError:
            return {}
        except (OSError, ValidationError) as error:
            raise PromptTemplateError(err("prompt_templates_read_failed")) from error

    def get(self, name: str) -> str:
        try:
            return self.load()[name]
        except KeyError as error:
            raise PromptTemplateError(err("prompt_template_missing")) from error

    def add(self, name: str, prompt: str) -> None:
        with self._edit() as templates:
            templates[self._new_name(templates, name)] = prompt

    def update(self, name: str, prompt: str) -> None:
        with self._edit() as templates:
            if name not in templates:
                raise PromptTemplateError(err("prompt_template_missing"))
            templates[name] = prompt

    def rename(self, name: str, new_name: str) -> None:
        with self._edit() as templates:
            prompt = templates.pop(name)
            templates[self._new_name(templates, new_name)] = prompt

    def remove(self, name: str) -> None:
        with self._edit() as templates:
            del templates[name]

    @staticmethod
    def _new_name(templates: dict[str, str], name: str) -> str:
        name = name.strip()
        if not name:
            raise PromptTemplateError(err("prompt_template_name_required"))
        if any(existing.casefold() == name.casefold() for existing in templates):
            raise PromptTemplateError(err("prompt_template_name_duplicate"))
        return name

    @contextmanager
    def _edit(self) -> Generator[dict[str, str]]:
        lock = QLockFile(f"{self._path}.lock")
        if not lock.tryLock(0):
            raise PromptTemplateError(err("prompt_templates_write_failed"))
        try:
            templates = self.load()
            yield templates
            self._save(templates)
        except KeyError as error:
            raise PromptTemplateError(err("prompt_template_missing")) from error
        finally:
            lock.unlock()

    def _save(self, templates: dict[str, str]) -> None:
        data = self._adapter.dump_json(templates, indent=2)
        file = QSaveFile(str(self._path))
        if not file.open(QIODevice.OpenModeFlag.WriteOnly):
            raise PromptTemplateError(err("prompt_templates_write_failed"))
        if file.write(data) != len(data):
            file.cancelWriting()
            raise PromptTemplateError(err("prompt_templates_write_failed"))
        if not file.commit():
            raise PromptTemplateError(err("prompt_templates_write_failed"))
