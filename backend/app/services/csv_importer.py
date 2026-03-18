import csv
import io
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.models.inventory import InventoryItem
from app.models.transaction import StockTransaction
from app.schemas.import_csv import ImportResult, ImportSummary, RowError

VALID_TRANSACTION_TYPES = {"restock", "sale", "adjustment"}


def _validate_row(row: dict, row_num: int) -> Tuple[Optional[dict], Optional[RowError]]:
    """
    Validate a single CSV row. Returns (cleaned_row, None) on success,
    or (None, RowError) on failure.
    """
    sku = row.get("sku", "").strip()
    warehouse = row.get("warehouse", "").strip()
    transaction_type = row.get("transaction_type", "").strip().lower()
    quantity_raw = row.get("quantity", "").strip()
    timestamp_raw = row.get("timestamp", "").strip()

    if not sku:
        return None, RowError(row=row_num, sku=None, error="sku is required")
    if len(sku) > 100:
        return None, RowError(row=row_num, sku=sku, error="sku exceeds 100 characters")

    if not warehouse:
        return None, RowError(row=row_num, sku=sku, error="warehouse is required")
    if len(warehouse) > 100:
        return None, RowError(row=row_num, sku=sku, error="warehouse exceeds 100 characters")

    if transaction_type not in VALID_TRANSACTION_TYPES:
        return None, RowError(
            row=row_num,
            sku=sku,
            error=f"transaction_type must be one of: restock, sale, adjustment — got '{transaction_type}'",
        )

    try:
        quantity = int(quantity_raw)
    except (ValueError, TypeError):
        return None, RowError(row=row_num, sku=sku, error="quantity must be an integer")

    if transaction_type == "restock" and quantity <= 0:
        return None, RowError(row=row_num, sku=sku, error="restock quantity must be positive")
    if transaction_type == "sale" and quantity <= 0:
        return None, RowError(row=row_num, sku=sku, error="sale quantity must be positive")
    if transaction_type == "adjustment" and quantity == 0:
        return None, RowError(row=row_num, sku=sku, error="adjustment quantity cannot be zero")

    try:
        timestamp = datetime.fromisoformat(timestamp_raw)
    except (ValueError, TypeError):
        return None, RowError(row=row_num, sku=sku, error="timestamp must be ISO 8601 format (e.g. 2026-03-01T09:00:00)")

    return {
        "sku": sku,
        "warehouse": warehouse,
        "transaction_type": transaction_type,
        "quantity": quantity,
        "timestamp": timestamp,
    }, None


def process_csv_import(file_content: bytes, db: Session) -> ImportResult:
    """
    Parse, validate, and apply a CSV file of inventory transactions.

    Strategy:
    - Validate all rows first, collecting errors.
    - Sort accepted rows by timestamp ascending (for correct oversell check ordering).
    - Apply all accepted rows in a single DB transaction.
    - Return summary + error details.
    """
    batch_id = str(uuid.uuid4())
    errors: List[RowError] = []
    accepted_rows: List[dict] = []

    try:
        text = file_content.decode("utf-8-sig")  # handle BOM
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
    except Exception:
        raise ValueError("File could not be parsed as CSV")

    total_rows = len(rows)

    for i, row in enumerate(rows, start=2):  # row 1 = header
        cleaned, error = _validate_row(row, i)
        if error:
            errors.append(error)
        else:
            accepted_rows.append(cleaned)

    # Sort by timestamp so oversell checks are applied in chronological order
    accepted_rows.sort(key=lambda r: r["timestamp"])

    # In-memory running totals to check oversell within the batch
    running_qty: Dict[str, int] = {}

    # Preload current quantities for all relevant skus
    skus = {r["sku"] for r in accepted_rows}
    for sku in skus:
        item = db.query(InventoryItem).filter_by(sku=sku).first()
        running_qty[sku] = item.quantity_on_hand if item else 0

    final_accepted: List[dict] = []
    for row_data in accepted_rows:
        key = row_data["sku"]
        current_qty = running_qty[key]
        tx_type = row_data["transaction_type"]
        qty = row_data["quantity"]

        if tx_type == "restock":
            new_qty = current_qty + qty
        elif tx_type == "sale":
            new_qty = current_qty - qty
            if new_qty < 0:
                errors.append(RowError(
                    row=0,
                    sku=row_data["sku"],
                    error=f"insufficient stock at {row_data['warehouse']}: would result in {new_qty} (current: {current_qty})",
                ))
                continue
        else:  # adjustment
            new_qty = current_qty + qty
            if new_qty < 0:
                errors.append(RowError(
                    row=0,
                    sku=row_data["sku"],
                    error=f"adjustment would result in negative stock at {row_data['warehouse']}: {new_qty} (current: {current_qty})",
                ))
                continue

        running_qty[key] = new_qty
        final_accepted.append({**row_data, "new_qty": new_qty})

    # Apply all accepted rows in one DB transaction
    now = datetime.utcnow()
    for row_data in final_accepted:
        sku = row_data["sku"]
        warehouse = row_data["warehouse"]

        item = db.query(InventoryItem).filter_by(sku=sku).first()
        if not item:
            # Auto-create item if not found
            item = InventoryItem(
                sku=sku,
                name="Unknown",
                category="Uncategorized",
                warehouse=warehouse,
                quantity_on_hand=0,
                reorder_threshold=10,
                last_updated=now,
            )
            db.add(item)
            db.flush()

        item.quantity_on_hand = row_data["new_qty"]
        item.last_updated = now

        tx = StockTransaction(
            sku=sku,
            warehouse=warehouse,
            transaction_type=row_data["transaction_type"],
            quantity=row_data["quantity"],
            timestamp=row_data["timestamp"],
            import_batch_id=batch_id,
            created_at=now,
        )
        db.add(tx)

    db.commit()

    return ImportResult(
        batch_id=batch_id,
        summary=ImportSummary(
            total_rows=total_rows,
            accepted=len(final_accepted),
            rejected=total_rows - len(final_accepted),
        ),
        errors=errors,
    )
