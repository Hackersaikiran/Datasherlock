"""Summary and scoring logic for analysis reports."""

from datetime import datetime

from app.schemas.report import Issue, IssueSeverity, ReportSummary

SEVERITY_WEIGHTS = {
    IssueSeverity.CRITICAL: 5,
    IssueSeverity.WARNING: 2,
    IssueSeverity.INFO: 1,
}


def build_summary(total_rows: int, issues: list[Issue]) -> ReportSummary:
    total_issues = sum(issue.count for issue in issues)

    issues_by_severity = {
        IssueSeverity.CRITICAL.value: 0,
        IssueSeverity.WARNING.value: 0,
        IssueSeverity.INFO.value: 0,
    }

    for issue in issues:
        issues_by_severity[issue.severity.value] += issue.count

    integrity_score = _compute_integrity_score(total_rows, issues)

    return ReportSummary(
        total_rows=total_rows,
        total_issues=total_issues,
        issues_by_severity=issues_by_severity,
        integrity_score=integrity_score,
        created_at=datetime.utcnow(),
    )


def _compute_integrity_score(total_rows: int, issues: list[Issue]) -> int:
    if total_rows <= 0:
        return 0

    weighted_issues = sum(SEVERITY_WEIGHTS[issue.severity] * issue.count for issue in issues)
    penalty = min(100, int((weighted_issues / total_rows) * 20))
    return max(0, 100 - penalty)
