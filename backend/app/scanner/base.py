from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import List


class Severity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class Dimension(str, Enum):
    STYLE = "style"
    QUALITY = "quality"
    SECURITY = "security"
    MAINTAINABILITY = "maintainability"


@dataclass
class Issue:
    file_path: str
    line_number: int
    column: int = 0
    severity: Severity = Severity.INFO
    dimension: Dimension = Dimension.QUALITY
    rule_id: str = ""
    message: str = ""
    suggestion: str = ""

    def to_dict(self):
        return {
            "file_path": self.file_path,
            "line_number": self.line_number,
            "column": self.column,
            "severity": self.severity.value,
            "dimension": self.dimension.value,
            "rule_id": self.rule_id,
            "message": self.message,
            "suggestion": self.suggestion,
        }


@dataclass
class ScanResult:
    language: str
    issues: List[Issue] = field(default_factory=list)
    skipped: List[str] = field(default_factory=list)  # 跳过的维度名


class BaseScanner(ABC):
    language: str

    @abstractmethod
    async def scan_style(self, code_path: str) -> List[Issue]:
        ...

    @abstractmethod
    async def scan_quality(self, code_path: str) -> List[Issue]:
        ...

    @abstractmethod
    async def scan_security(self, code_path: str) -> List[Issue]:
        ...

    @abstractmethod
    async def scan_maintainability(self, code_path: str) -> List[Issue]:
        ...
