from typing import Literal  # Literal is available in Python 3.8+

StockStatus = Literal["in_stock", "low_stock", "out_of_stock"]


def compute_stock_status(quantity_on_hand: int, reorder_threshold: int) -> StockStatus:
    """
    Compute stock status based on current quantity and reorder threshold.

    Rules:
    - out_of_stock: quantity == 0
    - low_stock: 0 < quantity <= reorder_threshold (inclusive at threshold,
      because the next sale will trigger a reorder)
    - in_stock: quantity > reorder_threshold
    """
    if quantity_on_hand == 0:
        return "out_of_stock"
    if quantity_on_hand <= reorder_threshold:
        return "low_stock"
    return "in_stock"
