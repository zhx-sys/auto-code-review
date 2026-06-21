from app.scanner.base import BaseScanner


_scanners: dict[str, BaseScanner] = {}


def register(language: str, scanner: BaseScanner):
    _scanners[language] = scanner


def get_scanner(language: str) -> BaseScanner | None:
    return _scanners.get(language)
