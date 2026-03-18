from typing import List

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.inventory import InventoryItem

router = APIRouter()


class WarehouseStockData(BaseModel):
    warehouse: str
    in_stock: int
    low_stock: int
    out_of_stock: int


class StockByWarehouseResponse(BaseModel):
    data: List[WarehouseStockData]


@router.get("/analytics/stock-by-warehouse", response_model=StockByWarehouseResponse)
def get_stock_by_warehouse(db: Session = Depends(get_db)):
    """
    Returns item count broken down by stock status for each warehouse.
    Powers the stacked bar chart on the frontend.
    """
    rows = (
        db.query(
            InventoryItem.warehouse,
            func.sum(
                case(
                    (
                        (InventoryItem.quantity_on_hand == 0),
                        1,
                    ),
                    else_=0,
                )
            ).label("out_of_stock"),
            func.sum(
                case(
                    (
                        (InventoryItem.quantity_on_hand > 0)
                        & (InventoryItem.quantity_on_hand <= InventoryItem.reorder_threshold),
                        1,
                    ),
                    else_=0,
                )
            ).label("low_stock"),
            func.sum(
                case(
                    (
                        (InventoryItem.quantity_on_hand > InventoryItem.reorder_threshold),
                        1,
                    ),
                    else_=0,
                )
            ).label("in_stock"),
        )
        .group_by(InventoryItem.warehouse)
        .order_by(InventoryItem.warehouse)
        .all()
    )

    return StockByWarehouseResponse(
        data=[
            WarehouseStockData(
                warehouse=row.warehouse,
                in_stock=row.in_stock or 0,
                low_stock=row.low_stock or 0,
                out_of_stock=row.out_of_stock or 0,
            )
            for row in rows
        ]
    )
