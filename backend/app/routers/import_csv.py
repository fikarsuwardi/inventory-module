from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.import_csv import ImportResult
from app.services.csv_importer import process_csv_import

router = APIRouter()


@router.post("/import/csv", response_model=ImportResult)
async def import_csv(
    file: UploadFile = File(..., description="CSV file with inventory transactions"),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(status_code=422, detail="Only .csv files are accepted")

    content = await file.read()

    try:
        result = process_csv_import(content, db)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return result
