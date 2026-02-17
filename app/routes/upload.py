"""Upload endpoint for dataset ingestion and analysis."""

from fastapi import APIRouter, File, UploadFile, HTTPException

from app.services.ingestion import load_dataframe
from app.services.analysis import analyze_dataframe
from app.services.reporting import build_summary
from app.services.ai_explainer import generate_explanation
from app.database.mongo import get_reports_collection
from app.schemas.report import ReportResponse
from app.utils.logging import get_logger

router = APIRouter(tags=["upload"])
logger = get_logger(__name__)


@router.post("/upload", response_model=ReportResponse)
async def upload_dataset(file: UploadFile = File(...)):
    try:
        dataframe, metadata = await load_dataframe(file)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        issues = analyze_dataframe(dataframe)
        summary = build_summary(len(dataframe), issues)
        ai_explanation = await generate_explanation(summary, issues, metadata)

        report_doc = {
            "metadata": metadata,
            "summary": summary.model_dump(),
            "issues": [issue.model_dump() for issue in issues],
            "ai_explanation": ai_explanation,
            "created_at": summary.created_at,
        }

        collection = get_reports_collection()
        result = await collection.insert_one(report_doc)

        logger.info("Report stored", extra={"scan_id": str(result.inserted_id)})

        return ReportResponse(
            scan_id=str(result.inserted_id),
            metadata=metadata,
            summary=summary,
            issues=issues,
            ai_explanation=ai_explanation,
            created_at=summary.created_at,
        )
    except Exception as exc:
        logger.error(f"Error processing dataset: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing dataset: {str(exc)}") from exc
