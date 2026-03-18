from datetime import datetime
import pytest

from app.models.inventory import InventoryItem


def seed_items(db, items: list[dict]):
    for data in items:
        item = InventoryItem(
            sku=data["sku"],
            name=data["name"],
            category=data.get("category", "Electronics"),
            warehouse=data.get("warehouse", "WH-East"),
            quantity_on_hand=data.get("quantity_on_hand", 50),
            reorder_threshold=data.get("reorder_threshold", 10),
            last_updated=data.get("last_updated", datetime.utcnow()),
        )
        db.add(item)
    db.commit()


def test_get_items_returns_paginated_response(client, db):
    items = [{"sku": f"SKU-{i:03}", "name": f"Item {i}"} for i in range(1, 26)]
    seed_items(db, items)

    response = client.get("/api/v1/items?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 10
    assert data["total"] == 25
    assert data["total_pages"] == 3
    assert data["page"] == 1


def test_get_items_search_by_name(client, db):
    seed_items(db, [
        {"sku": "SKU-001", "name": "Wireless Mouse"},
        {"sku": "SKU-002", "name": "Mechanical Keyboard"},
        {"sku": "SKU-003", "name": "USB Hub"},
    ])
    response = client.get("/api/v1/items?search=mouse")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["name"] == "Wireless Mouse"


def test_get_items_filter_by_stock_status(client, db):
    seed_items(db, [
        {"sku": "SKU-001", "name": "Item A", "quantity_on_hand": 0, "reorder_threshold": 10},
        {"sku": "SKU-002", "name": "Item B", "quantity_on_hand": 0, "reorder_threshold": 10},
        {"sku": "SKU-003", "name": "Item C", "quantity_on_hand": 50, "reorder_threshold": 10},
    ])
    response = client.get("/api/v1/items?stock_status=out_of_stock")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    for item in data["items"]:
        assert item["stock_status"] == "out_of_stock"
        assert item["quantity_on_hand"] == 0


def test_get_items_sort_by_quantity_desc(client, db):
    seed_items(db, [
        {"sku": "SKU-001", "name": "Item A", "quantity_on_hand": 10},
        {"sku": "SKU-002", "name": "Item B", "quantity_on_hand": 100},
        {"sku": "SKU-003", "name": "Item C", "quantity_on_hand": 50},
    ])
    response = client.get("/api/v1/items?sort_by=quantity_on_hand&sort_order=desc")
    assert response.status_code == 200
    quantities = [i["quantity_on_hand"] for i in response.json()["items"]]
    assert quantities == sorted(quantities, reverse=True)


def test_get_item_by_id(client, db):
    seed_items(db, [{"sku": "SKU-001", "name": "Laptop"}])
    item_id = db.query(InventoryItem).filter_by(sku="SKU-001").first().item_id
    response = client.get(f"/api/v1/items/{item_id}")
    assert response.status_code == 200
    assert response.json()["sku"] == "SKU-001"


def test_get_item_not_found(client, db):
    response = client.get("/api/v1/items/99999")
    assert response.status_code == 404


def test_get_items_meta(client, db):
    seed_items(db, [
        {"sku": "SKU-001", "name": "A", "category": "Electronics", "warehouse": "WH-East"},
        {"sku": "SKU-002", "name": "B", "category": "Furniture", "warehouse": "WH-West"},
    ])
    response = client.get("/api/v1/items/meta")
    assert response.status_code == 200
    data = response.json()
    assert "Electronics" in data["categories"]
    assert "Furniture" in data["categories"]
    assert "WH-East" in data["warehouses"]
