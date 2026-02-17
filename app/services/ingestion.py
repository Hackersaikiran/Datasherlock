"""Dataset ingestion logic for CSV/JSON uploads."""

from io import BytesIO
from typing import Tuple

import pandas as pd
from fastapi import UploadFile


async def load_dataframe(file: UploadFile) -> Tuple[pd.DataFrame, dict]:
    if not file.filename:
        raise ValueError("File name is required")

    content = await file.read()
    if not content:
        raise ValueError("Uploaded file is empty")

    file_name = file.filename
    file_type = (file.content_type or "").lower()

    if file_name.lower().endswith(".csv") or "csv" in file_type:
        dataframe = pd.read_csv(BytesIO(content))
    elif file_name.lower().endswith(".json") or "json" in file_type:
        try:
            dataframe = pd.read_json(BytesIO(content))
        except ValueError:
            dataframe = pd.read_json(BytesIO(content), lines=True)
    else:
        raise ValueError("Unsupported file type. Only CSV and JSON are allowed.")

    if dataframe.empty:
        raise ValueError("Uploaded dataset contains no rows")

    metadata = {
        "file_name": file_name,
        "file_type": "csv" if ".csv" in file_name.lower() else "json",
        "columns": list(dataframe.columns),
        "row_count": int(len(dataframe)),
    }

    return dataframe, metadata
