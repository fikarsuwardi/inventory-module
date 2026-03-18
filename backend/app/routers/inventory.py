import math
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.inventory import InventoryItem
from app.schemas.inventory import InventoryItemResponse, ItemsMetaResponse, PaginatedItemsResponse
from app.services.stock_status import compute_stock_status

router = APIRouter()

SortBy = Literal["name", "quantity_on_hand", "last_updated"]
SortOrder = Literal["asc", "desc"]
StockStatusFilter = Literal["in_stock", "low_stock", "out_of_stock"]


def _to_response(item: InventoryItem) -> InventoryItemResponse:
    return InventoryItemResponse(
        item_id=item.item_id,
        sku=item.sku,
        name=item.name,
        category=item.category,
        warehouse=item.warehouse,
        quantity_on_hand=item.quantity_on_hand,
        reorder_threshold=item.reorder_threshold,
        last_updated=item.last_updated,
        stock_status=compute_stock_status(item.quantity_on_hand, item.reorder_threshold),
    )


@router.get("/items/meta", response_model=ItemsMetaResponse)
def get_items_meta(db: Session = Depends(get_db)):
    """Return distinct categories and warehouses for filter dropdowns."""
    categories = sorted([r[0] for r in db.query(InventoryItem.category).distinct().all()])
    warehouses = sorted([r[0] for r in db.query(InventoryItem.warehouse).distinct().all()])
    return ItemsMetaResponse(categories=categories, warehouses=warehouses)


@router.get("/items", response_model=PaginatedItemsResponse)
def get_items(
    search: Optional[str] = Query(None, description="Search by name or SKU"),
    category: Optional[str] = Query(None),
    warehouse: Optional[str] = Query(None),
    stock_status: Optional[StockStatusFilter] = Query(None),
    sort_by: SortBy = Query("name"),
    sort_order: SortOrder = Query("asc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(InventoryItem)

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                InventoryItem.name.ilike(pattern),
                InventoryItem.sku.ilike(pattern),
            )
        )
    if category:
        query = query.filter(InventoryItem.category == category)
    if warehouse:
        query = query.filter(InventoryItem.warehouse == warehouse)

    # Fetch all matching items (needed for server-side stock_status filter)
    all_items = query.all()

    # Apply stock_status filter in Python (computed field, not in DB)
    if stock_status:
        all_items = [
            item for item in all_items
            if compute_stock_status(item.quantity_on_hand, item.reorder_threshold) == stock_status
        ]

    # Sorting
    reverse = sort_order == "desc"
    if sort_by == "name":
        all_items.sort(key=lambda x: x.name.lower(), reverse=reverse)
    elif sort_by == "quantity_on_hand":
        all_items.sort(key=lambda x: x.quantity_on_hand, reverse=reverse)
    elif sort_by == "last_updated":
        all_items.sort(key=lambda x: x.last_updated, reverse=reverse)

    total = len(all_items)
    total_pages = max(1, math.ceil(total / page_size))
    offset = (page - 1) * page_size
    page_items = all_items[offset: offset + page_size]

    return PaginatedItemsResponse(
        items=[_to_response(item) for item in page_items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/items/{item_id}", response_model=InventoryItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.item_id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return _to_response(item)
