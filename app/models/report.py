"""Typed representation of stored report documents."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class ReportDocument:
    metadata: dict[str, Any]
    summary: dict[str, Any]
    issues: list[dict[str, Any]]
    ai_explanation: str | None
    created_at: datetime
