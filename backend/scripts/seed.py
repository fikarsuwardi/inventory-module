"""
Seed script: inserts 50 realistic inventory items across 3 categories and 3 warehouses.
Run from the backend/ directory:
    python scripts/seed.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
import random

from app.database import Base, SessionLocal, engine
from app.models.inventory import InventoryItem

Base.metadata.create_all(bind=engine)

CATEGORIES = ["Electronics", "Furniture", "Stationery"]
WAREHOUSES = ["WH-East", "WH-West", "WH-Central"]

ITEMS = [
    # Electronics
    ("SKU-E001", "Laptop Pro 15", "Electronics"),
    ("SKU-E002", "Wireless Mouse", "Electronics"),
    ("SKU-E003", "Mechanical Keyboard", "Electronics"),
    ("SKU-E004", "USB-C Hub", "Electronics"),
    ("SKU-E005", "27\" Monitor", "Electronics"),
    ("SKU-E006", "Webcam HD", "Electronics"),
    ("SKU-E007", "Headset Noise-Cancel", "Electronics"),
    ("SKU-E008", "Docking Station", "Electronics"),
    ("SKU-E009", "External SSD 1TB", "Electronics"),
    ("SKU-E010", "Portable Charger", "Electronics"),
    ("SKU-E011", "Smart Speaker", "Electronics"),
    ("SKU-E012", "Tablet 10\"", "Electronics"),
    ("SKU-E013", "Ethernet Switch", "Electronics"),
    ("SKU-E014", "HDMI Cable 2m", "Electronics"),
    ("SKU-E015", "Power Strip 6-port", "Electronics"),
    # Furniture
    ("SKU-F001", "Ergonomic Chair", "Furniture"),
    ("SKU-F002", "Standing Desk", "Furniture"),
    ("SKU-F003", "Monitor Arm", "Furniture"),
    ("SKU-F004", "Filing Cabinet", "Furniture"),
    ("SKU-F005", "Bookshelf 5-tier", "Furniture"),
    ("SKU-F006", "Meeting Table", "Furniture"),
    ("SKU-F007", "Locker Unit", "Furniture"),
    ("SKU-F008", "Visitor Chair", "Furniture"),
    ("SKU-F009", "Whiteboard 90x120", "Furniture"),
    ("SKU-F010", "Footrest", "Furniture"),
    ("SKU-F011", "Desk Organizer", "Furniture"),
    ("SKU-F012", "Cable Management Tray", "Furniture"),
    ("SKU-F013", "Room Divider", "Furniture"),
    ("SKU-F014", "Storage Ottoman", "Furniture"),
    ("SKU-F015", "Wall-Mount Shelf", "Furniture"),
    # Stationery
    ("SKU-S001", "A4 Paper Ream", "Stationery"),
    ("SKU-S002", "Ballpoint Pen Box", "Stationery"),
    ("SKU-S003", "Sticky Notes Pack", "Stationery"),
    ("SKU-S004", "Stapler Heavy Duty", "Stationery"),
    ("SKU-S005", "Staple Refills", "Stationery"),
    ("SKU-S006", "Scissors", "Stationery"),
    ("SKU-S007", "Tape Dispenser", "Stationery"),
    ("SKU-S008", "Whiteboard Marker Set", "Stationery"),
    ("SKU-S009", "Highlighter Pack", "Stationery"),
    ("SKU-S010", "Binder A4", "Stationery"),
    ("SKU-S011", "Index Tabs", "Stationery"),
    ("SKU-S012", "Rubber Band Box", "Stationery"),
    ("SKU-S013", "Correction Fluid", "Stationery"),
    ("SKU-S014", "Envelope Box", "Stationery"),
    ("SKU-S015", "Notebook Hardcover", "Stationery"),
    ("SKU-S016", "Clipboard", "Stationery"),
    ("SKU-S017", "Pencil Case", "Stationery"),
    ("SKU-S018", "Ruler 30cm", "Stationery"),
    ("SKU-S019", "Calculator", "Stationery"),
    ("SKU-S020", "Stamp Pad", "Stationery"),
]

random.seed(42)

def make_items():
    items = []
    used_sku_warehouse = set()

    for sku, name, category in ITEMS:
        warehouse = random.choice(WAREHOUSES)
        key = (sku, warehouse)
        if key in used_sku_warehouse:
            continue
        used_sku_warehouse.add(key)

        # Vary quantities to get all three statuses
        threshold = random.choice([5, 10, 15, 20])
        rand = random.random()
        if rand < 0.15:
            qty = 0  # out of stock
        elif rand < 0.35:
            qty = random.randint(1, threshold)  # low stock
        else:
            qty = random.randint(threshold + 1, threshold + 100)  # in stock

        days_ago = random.randint(0, 90)
        last_updated = datetime.utcnow() - timedelta(days=days_ago)

        items.append(InventoryItem(
            sku=sku,
            name=name,
            category=category,
            warehouse=warehouse,
            quantity_on_hand=qty,
            reorder_threshold=threshold,
            last_updated=last_updated,
        ))
    return items


def main():
    db = SessionLocal()
    try:
        existing = db.query(InventoryItem).count()
        if existing > 0:
            print(f"Database already has {existing} items. Skipping seed.")
            return

        items = make_items()
        db.add_all(items)
        db.commit()
        print(f"Seeded {len(items)} inventory items successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
