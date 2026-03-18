from typing import List, Optional

from pydantic import BaseModel


class RowError(BaseModel):
    row: int
    sku: Optional[str]
    error: str


class ImportSummary(BaseModel):
    total_rows: int
    accepted: int
    rejected: int


class ImportResult(BaseModel):
    batch_id: str
    summary: ImportSummary
    errors: List[RowError]
