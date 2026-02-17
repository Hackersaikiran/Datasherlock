"""Data integrity checks for uploaded datasets."""

from __future__ import annotations

import re

import pandas as pd

from app.schemas.report import Issue, IssueSeverity
from app.utils.validators import (
    validate_schema,
    find_invalid_emails,
    find_invalid_dates,
)

NON_NEGATIVE_PATTERNS = re.compile(
    r"(age|count|qty|quantity|amount|price|total|score|balance|cost|value)", re.IGNORECASE
)


def analyze_dataframe(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []

    issues.extend(_detect_missing_values(dataframe))
    issues.extend(_detect_duplicates(dataframe))
    issues.extend(_detect_empty_columns(dataframe))
    issues.extend(validate_schema(dataframe))
    issues.extend(_detect_negative_values(dataframe))
    issues.extend(_detect_outliers(dataframe))
    issues.extend(find_invalid_emails(dataframe))
    issues.extend(find_invalid_dates(dataframe))

    return issues


def _detect_missing_values(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []
    missing_counts = dataframe.isna().sum()

    for column, count in missing_counts.items():
        if count > 0:
            issues.append(
                Issue(
                    issue_type="missing_values",
                    severity=IssueSeverity.WARNING,
                    column=column,
                    count=int(count),
                    message=f"{count} missing values detected in {column}.",
                )
            )

    return issues


def _detect_duplicates(dataframe: pd.DataFrame) -> list[Issue]:
    duplicate_count = int(dataframe.duplicated().sum())
    if duplicate_count == 0:
        return []

    return [
        Issue(
            issue_type="duplicate_rows",
            severity=IssueSeverity.WARNING,
            column=None,
            count=duplicate_count,
            message=f"{duplicate_count} duplicate rows detected.",
        )
    ]


def _detect_empty_columns(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []
    for column in dataframe.columns:
        series = dataframe[column]
        empty_mask = series.isna() | series.astype(str).str.strip().eq("")
        if empty_mask.all():
            issues.append(
                Issue(
                    issue_type="empty_column",
                    severity=IssueSeverity.CRITICAL,
                    column=column,
                    count=int(empty_mask.sum()),
                    message=f"Column {column} is empty.",
                )
            )

    return issues


def _detect_negative_values(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []
    numeric_columns = dataframe.select_dtypes(include=["number"]).columns

    for column in numeric_columns:
        if not NON_NEGATIVE_PATTERNS.search(str(column)):
            continue

        negatives = dataframe[column] < 0
        count = int(negatives.sum())
        if count:
            issues.append(
                Issue(
                    issue_type="negative_values",
                    severity=IssueSeverity.WARNING,
                    column=column,
                    count=count,
                    message=f"{count} negative values found in {column}.",
                )
            )

    return issues


def _detect_outliers(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []
    numeric_columns = dataframe.select_dtypes(include=["number"]).columns

    for column in numeric_columns:
        series = dataframe[column].dropna()
        if series.empty:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outliers = series[(series < lower_bound) | (series > upper_bound)]
        count = int(outliers.count())
        if count:
            issues.append(
                Issue(
                    issue_type="outliers",
                    severity=IssueSeverity.INFO,
                    column=column,
                    count=count,
                    message=f"{count} outliers detected in {column} using IQR.",
                )
            )

    return issues
