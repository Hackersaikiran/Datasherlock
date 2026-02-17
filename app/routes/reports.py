"""Report retrieval endpoints."""

from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from bson import ObjectId

from app.database.mongo import get_reports_collection
from app.utils.logging import get_logger

router = APIRouter(tags=["reports"])
logger = get_logger(__name__)


@router.get("/report/{scan_id}")
async def get_report(scan_id: str):
    try:
        collection = get_reports_collection()
        object_id = ObjectId(scan_id)
        report = await collection.find_one({"_id": object_id})
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        report["scan_id"] = str(report.pop("_id"))
        return {"success": True, "report": report}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Error retrieving report: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error retrieving report: {str(exc)}") from exc


@router.get("/history")
async def get_history(limit: int = Query(50, ge=1, le=200)):
    try:
        collection = get_reports_collection()
        cursor = collection.find({}).sort("created_at", -1).limit(limit)

        reports = []
        async for report in cursor:
            report["scan_id"] = str(report.pop("_id"))
            reports.append(report)

        return {"success": True, "count": len(reports), "reports": reports, "retrieved_at": datetime.utcnow()}
    except Exception as exc:
        logger.error(f"Error retrieving history: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(exc)}") from exc
