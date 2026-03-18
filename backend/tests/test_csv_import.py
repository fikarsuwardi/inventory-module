import pytest
from app.models.inventory import InventoryItem
from app.services.csv_importer import process_csv_import


def make_csv(*rows: str) -> bytes:
    header = "sku,warehouse,transaction_type,quantity,timestamp"
    lines = [header] + list(rows)
    return "\n".join(lines).encode()


def seed_item(db, sku, warehouse, qty=50, threshold=10):
    from datetime import datetime
    item = InventoryItem(
        sku=sku, name="Test Item", category="Test",
        warehouse=warehouse, quantity_on_hand=qty,
        reorder_threshold=threshold, last_updated=datetime.utcnow(),
    )
    db.add(item)
    db.commit()
    return item


# --- Valid rows ---

def test_valid_restock_accepted(db):
    seed_item(db, "SKU-001", "WH-East", qty=10)
    csv = make_csv("SKU-001,WH-East,restock,50,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.accepted == 1
    assert result.summary.rejected == 0
    item = db.query(InventoryItem).filter_by(sku="SKU-001", warehouse="WH-East").first()
    assert item.quantity_on_hand == 60


def test_valid_sale_accepted(db):
    seed_item(db, "SKU-001", "WH-East", qty=50)
    csv = make_csv("SKU-001,WH-East,sale,20,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.accepted == 1
    item = db.query(InventoryItem).filter_by(sku="SKU-001", warehouse="WH-East").first()
    assert item.quantity_on_hand == 30


def test_valid_adjustment_negative(db):
    seed_item(db, "SKU-001", "WH-East", qty=50)
    csv = make_csv("SKU-001,WH-East,adjustment,-10,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.accepted == 1
    item = db.query(InventoryItem).filter_by(sku="SKU-001", warehouse="WH-East").first()
    assert item.quantity_on_hand == 40


# --- Validation errors ---

def test_missing_sku_rejected(db):
    csv = make_csv(",WH-East,restock,50,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.rejected == 1
    assert any("sku is required" in e.error for e in result.errors)


def test_invalid_transaction_type_rejected(db):
    csv = make_csv("SKU-001,WH-East,return,50,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.rejected == 1
    assert any("transaction_type" in e.error for e in result.errors)


def test_non_integer_quantity_rejected(db):
    csv = make_csv("SKU-001,WH-East,restock,abc,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.rejected == 1
    assert any("quantity must be an integer" in e.error for e in result.errors)


def test_restock_zero_quantity_rejected(db):
    csv = make_csv("SKU-001,WH-East,restock,0,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.rejected == 1


def test_adjustment_zero_quantity_rejected(db):
    csv = make_csv("SKU-001,WH-East,adjustment,0,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.rejected == 1


def test_invalid_timestamp_rejected(db):
    csv = make_csv("SKU-001,WH-East,restock,50,not-a-date")
    result = process_csv_import(csv, db)
    assert result.summary.rejected == 1
    assert any("ISO 8601" in e.error for e in result.errors)


# --- Oversell protection ---

def test_sale_oversell_rejected(db):
    seed_item(db, "SKU-001", "WH-East", qty=5)
    csv = make_csv("SKU-001,WH-East,sale,10,2026-03-01T09:00:00")
    result = process_csv_import(csv, db)
    assert result.summary.accepted == 0
    assert result.summary.rejected == 1
    assert any("insufficient stock" in e.error for e in result.errors)


# --- Partial success ---

def test_partial_success_counts(db):
    seed_item(db, "SKU-001", "WH-East", qty=50)
    csv = make_csv(
        "SKU-001,WH-East,restock,10,2026-03-01T09:00:00",   # valid
        ",WH-East,restock,10,2026-03-01T09:00:00",           # invalid: no sku
        "SKU-001,WH-East,restock,20,2026-03-01T10:00:00",   # valid
    )
    result = process_csv_import(csv, db)
    assert result.summary.total_rows == 3
    assert result.summary.accepted == 2
    assert result.summary.rejected == 1


def test_accepted_rows_committed_when_others_rejected(db):
    seed_item(db, "SKU-001", "WH-East", qty=50)
    csv = make_csv(
        "SKU-001,WH-East,restock,25,2026-03-01T09:00:00",  # valid
        ",WH-East,restock,10,2026-03-01T09:00:00",          # invalid
    )
    process_csv_import(csv, db)
    item = db.query(InventoryItem).filter_by(sku="SKU-001", warehouse="WH-East").first()
    assert item.quantity_on_hand == 75  # 50 + 25
