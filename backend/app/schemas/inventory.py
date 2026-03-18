from datetime import datetime
from typing import List, Literal

from pydantic import BaseModel


StockStatus = Literal["in_stock", "low_stock", "out_of_stock"]


class InventoryItemResponse(BaseModel):
    item_id: int
    sku: str
    name: str
    category: str
    warehouse: str
    quantity_on_hand: int
    reorder_threshold: int
    last_updated: datetime
    stock_status: StockStatus

    model_config = {"from_attributes": True}


class PaginatedItemsResponse(BaseModel):
    items: List[InventoryItemResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ItemsMetaResponse(BaseModel):
    categories: List[str]
    warehouses: List[str]
