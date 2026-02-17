"""Validation utilities for schema checks and format validation."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

import pandas as pd
from pydantic import ValidationError, create_model
from pydantic.types import StrictBool, StrictFloat, StrictInt, StrictStr

from app.schemas.report import Issue, IssueSeverity

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_schema(dataframe: pd.DataFrame, sample_limit: int = 1000) -> list[Issue]:
    issues: list[Issue] = []
    model = _build_schema_model(dataframe)

    type_errors: dict[str, int] = {}

    for index, row in dataframe.head(sample_limit).iterrows():
        try:
            model(**row.to_dict())
        except ValidationError as exc:
            for error in exc.errors():
                column = str(error.get("loc", ["unknown"])[0])
                type_errors[column] = type_errors.get(column, 0) + 1

    for column, count in type_errors.items():
        issues.append(
            Issue(
                issue_type="inconsistent_types",
                severity=IssueSeverity.CRITICAL,
                column=column,
                count=count,
                message=f"{count} rows failed schema validation for {column}.",
            )
        )

    return issues


def find_invalid_emails(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []
    for column in dataframe.columns:
        if "email" not in str(column).lower():
            continue
        series = dataframe[column].dropna().astype(str)
        invalid_mask = ~series.str.match(EMAIL_PATTERN)
        count = int(invalid_mask.sum())
        if count:
            issues.append(
                Issue(
                    issue_type="invalid_email",
                    severity=IssueSeverity.WARNING,
                    column=column,
                    count=count,
                    message=f"{count} invalid emails detected in {column}.",
                )
            )

    return issues


def find_invalid_dates(dataframe: pd.DataFrame) -> list[Issue]:
    issues: list[Issue] = []
    for column in dataframe.columns:
        lowered = str(column).lower()
        if "date" not in lowered and "time" not in lowered:
            continue

        series = dataframe[column]
        non_null = series.dropna()
        if non_null.empty:
            continue

        parsed = pd.to_datetime(non_null, errors="coerce", utc=False)
        invalid_mask = parsed.isna()
        count = int(invalid_mask.sum())
        if count:
            issues.append(
                Issue(
                    issue_type="invalid_date",
                    severity=IssueSeverity.WARNING,
                    column=column,
                    count=count,
                    message=f"{count} invalid dates detected in {column}.",
                )
            )

    return issues


def _build_schema_model(dataframe: pd.DataFrame):
    fields: dict[str, tuple[type[Any], Any]] = {}

    for column in dataframe.columns:
        dtype = dataframe[column].dtype
        if pd.api.types.is_integer_dtype(dtype):
            field_type = StrictInt | None
        elif pd.api.types.is_float_dtype(dtype):
            field_type = StrictFloat | None
        elif pd.api.types.is_bool_dtype(dtype):
            field_type = StrictBool | None
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            field_type = datetime | None
        else:
            field_type = StrictStr | None

        fields[column] = (field_type, None)

    return create_model("DatasetRow", **fields)
