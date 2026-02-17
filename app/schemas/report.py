"""Schemas for reporting API responses and stored documents."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class IssueSeverity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class Issue(BaseModel):
    issue_type: str
    severity: IssueSeverity
    column: str | None = None
    count: int = 0
    message: str


class ReportSummary(BaseModel):
    total_rows: int
    total_issues: int
    issues_by_severity: dict[str, int]
    integrity_score: int
    created_at: datetime


class ReportResponse(BaseModel):
    success: bool = True
    scan_id: str
    metadata: dict[str, Any]
    summary: ReportSummary
    issues: list[Issue]
    ai_explanation: str | None = None
    created_at: datetime
