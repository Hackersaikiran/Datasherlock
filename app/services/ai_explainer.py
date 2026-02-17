"""Hugging Face integration for human-readable debugging explanations."""

import httpx

from app.config import settings
from app.schemas.report import Issue, ReportSummary
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def generate_explanation(summary: ReportSummary, issues: list[Issue], metadata: dict) -> str | None:
    if not settings.hf_api_key:
        logger.info("HF API key missing; skipping AI explanation")
        return None

    issue_lines = [
        f"- {issue.issue_type} ({issue.severity.value}): {issue.message}" for issue in issues
    ]

    prompt = "\n".join(
        [
            "You are a data quality assistant.",
            "Summarize the most critical data integrity issues and provide debugging advice.",
            f"Dataset: {metadata.get('file_name')}",
            f"Rows: {summary.total_rows}",
            f"Integrity score: {summary.integrity_score}",
            "Issues:",
            *issue_lines,
        ]
    )

    url = f"{settings.hf_api_url}/{settings.hf_model}"
    headers = {
        "Authorization": f"Bearer {settings.hf_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "inputs": prompt,
        "parameters": {
            "temperature": 0.2,
            "max_new_tokens": 300,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
    except Exception as exc:
        logger.warning("Hugging Face call failed", extra={"error": str(exc)})
        return None

    data = response.json()
    if isinstance(data, list) and data:
        return data[0].get("generated_text", "").strip() or None
    if isinstance(data, dict):
        return data.get("generated_text", "").strip() or None
    return None
