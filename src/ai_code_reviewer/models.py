"""Finding data model."""

from dataclasses import asdict, dataclass
from typing import Literal

Severity = Literal["low", "medium", "high", "critical"]


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    severity: Severity
    message: str
    path: str
    line: int
    suggestion: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
