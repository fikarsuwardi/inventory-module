# Inventory Module

A full-stack inventory management system built with **FastAPI** (Python) and **React** (TypeScript), featuring bulk CSV import, stock status tracking, and visual analytics.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.9+, FastAPI, SQLAlchemy, PostgreSQL 16 |
| Frontend | React 18, TypeScript, Vite, Mantine UI v7 |
| Data Fetching | TanStack Query (React Query) |
| Charts | Recharts |
| HTTP Client | Axios |
| Testing | pytest (backend), pytest-asyncio |
| Containerization | Docker, Docker Compose |

---

## ERD (Entity Relationship Diagram)

```mermaid
erDiagram
    INVENTORY_ITEMS {
        int     item_id             PK "auto-increment"
        string  sku                 "NOT NULL, UNIQUE, max 100"
        string  name                "NOT NULL, max 255"
        string  category            "NOT NULL, max 100"
        string  warehouse           "NOT NULL, max 100"
        int     quantity_on_hand    "NOT NULL, DEFAULT 0, CHECK >= 0"
        int     reorder_threshold   "NOT NULL, DEFAULT 10, CHECK >= 0"
        datetime last_updated       "NOT NULL"
    }

    STOCK_TRANSACTIONS {
        int     id                  PK "auto-increment"
        string  sku                 "NOT NULL, max 100"
        string  warehouse           "NOT NULL, max 100"
        string  transaction_type    "restock | sale | adjustment"
        int     quantity            "NOT NULL, selalu positif"
        datetime timestamp          "NOT NULL, waktu transaksi (dari CSV)"
        string  import_batch_id     "NOT NULL, UUID per upload CSV"
        datetime created_at         "NOT NULL, waktu insert ke DB"
    }

    INVENTORY_ITEMS ||--o{ STOCK_TRANSACTIONS : "sku + warehouse (logical)"
```

> **Catatan:** Tidak ada foreign key fisik antara dua tabel ini.
> Relasi dibangun secara logis melalui kombinasi `(sku, warehouse)`.
> Ini memungkinkan transaksi CSV diimport meskipun item belum ada di katalog
> (sistem akan membuat baris baru di `inventory_items` secara otomatis).

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (React)                  │
│  InventoryPage → FilterBar, InventoryTable, Charts   │
│  ImportModal → Dropzone + ImportResult               │
│  TanStack Query ← Axios ← REST API                  │
└────────────────────────┬────────────────────────────┘
                         │ HTTP (REST)
┌────────────────────────▼────────────────────────────┐
│                  Backend (FastAPI)                   │
│  Routers: /items  /import/csv  /analytics            │
│  Services: stock_status  csv_importer                │
│  ORM: SQLAlchemy + PostgreSQL                        │
└─────────────────────────────────────────────────────┘
```

### Backend structure

```
backend/app/
├── main.py              # App factory, CORS, router registration
├── database.py          # SQLAlchemy engine + session
├── models/              # ORM models (InventoryItem, StockTransaction)
├── schemas/             # Pydantic request/response schemas
├── routers/             # HTTP route handlers
├── services/            # Business logic (pure functions)
└── core/config.py       # Settings via pydantic-settings
```

---

## Setup Instructions

### Prerequisites

- Python 3.9+
- Node 18+
- PostgreSQL 16 (running locally on port 5432)
- (Optional) Docker + Docker Compose — PostgreSQL sudah termasuk di dalam

---

### Option A: Run locally

**Backend**

Pastikan PostgreSQL sudah berjalan, lalu buat database-nya (cukup sekali):
```sql
-- Jalankan di psql atau pgAdmin
CREATE DATABASE inventory_db;
```

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate    # macOS/Linux
# .venv\Scripts\activate     # Windows

# Install dependencies (termasuk psycopg2-binary driver PostgreSQL)
pip install -r requirements.txt

# Seed the database with sample data
python scripts/seed.py

# Start the server (tabel dibuat otomatis saat startup)
uvicorn app.main:app --reload
```

Backend runs at **http://localhost:8000**. API docs at **http://localhost:8000/docs**.

**Frontend**

```bash
cd frontend

npm install
npm run dev
```

Frontend runs at **http://localhost:5173**.

---

### Option B: Docker Compose

```bash
# From the inventory-module/ directory
docker compose up --build
```

- Frontend: **http://localhost:3000**
- Backend API: **http://localhost:8000/docs**

> Docker Compose sudah menyertakan service PostgreSQL — tidak perlu install PostgreSQL lokal. Nginx reverse proxy meneruskan `/api/*` ke backend, menghilangkan masalah CORS.

---

## How to Run Tests

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v
```

Expected output: **29 tests pass**.

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/v1/items` | List items with filtering, sorting, pagination |
| GET | `/api/v1/items/{id}` | Single item detail |
| GET | `/api/v1/items/meta` | Distinct categories + warehouses for dropdowns |
| POST | `/api/v1/import/csv` | Bulk import via CSV upload |
| GET | `/api/v1/analytics/stock-by-warehouse` | Chart data |
| GET | `/health` | Health check |

### GET /api/v1/items query parameters

| Param | Type | Description |
|---|---|---|
| `search` | string | Substring match on name or SKU |
| `category` | string | Exact match filter |
| `warehouse` | string | Exact match filter |
| `stock_status` | enum | `in_stock` / `low_stock` / `out_of_stock` |
| `sort_by` | enum | `name` / `quantity_on_hand` / `last_updated` |
| `sort_order` | enum | `asc` / `desc` |
| `page` | int | 1-indexed (default: 1) |
| `page_size` | int | 1–100 (default: 20) |

---

## CSV Import Format

```csv
sku,warehouse,transaction_type,quantity,timestamp
SKU-001,WH-East,restock,100,2026-03-01T09:00:00
SKU-002,WH-West,sale,5,2026-03-01T10:30:00
SKU-003,WH-Central,adjustment,-10,2026-03-01T11:00:00
```

A `sample_import.csv` file is included in the root directory (contains both valid and invalid rows to demo error handling).

---

## Assumptions

### Stock Status Logic

```
out_of_stock  quantity == 0
low_stock     0 < quantity <= reorder_threshold  (inclusive at threshold)
in_stock      quantity > reorder_threshold
```

**Why inclusive at threshold:** If quantity equals the threshold exactly, the next sale will push it below — so it is already in a state that warrants a reorder. This matches common warehouse practice.

**Stock status is computed on read, never stored.** This ensures the value is always accurate and eliminates the need for a background sync job.

### CSV Import

- **Partial success:** All valid rows are applied together in one DB transaction. Invalid rows are rejected and reported, but do not block the valid ones.
- **Oversell protection:** A `sale` row is rejected if it would reduce `quantity_on_hand` below zero. The check uses the running total within the batch (rows processed in timestamp order), so a restock + sale in the same file will be evaluated correctly.
- **New SKU/warehouse:** If a CSV row references a SKU+warehouse combination not yet in `inventory_items`, the system creates the item row automatically with `name="Unknown"`, `category="Uncategorized"`, `reorder_threshold=10`. This lets warehouse teams import transactions without pre-populating the product catalog.
- **Batch audit trail:** Every CSV upload gets a UUID (`batch_id`), stored on each `stock_transactions` row it creates. This enables per-batch auditing or rollback without affecting other imports.

### Transaction Quantity Rules

| Type | Quantity constraint | DB delta |
|---|---|---|
| restock | Must be > 0 | `qty += quantity` |
| sale | Must be > 0 | `qty -= quantity` (reject if result < 0) |
| adjustment | Any non-zero integer | `qty += quantity` (reject if result < 0) |

---

## Tradeoffs & Limitations

- **SQLite instead of PostgreSQL:** Zero setup for reviewers. Production would use PostgreSQL for concurrent writes and full-text search (`pg_trgm` index for SKU/name search).
- **Server-side stock_status filter:** Because `stock_status` is a computed field (not stored), the filter is applied in Python after DB query. For large datasets (>100k rows), this would be inefficient. In production, a generated column or materialized view would handle this.
- **No authentication:** Out of scope for the assessment, but a production system would add JWT/session-based auth.
- **Single warehouse per SKU row:** The schema models one row per `(sku, warehouse)` pair. This is realistic for multi-warehouse operations but means a SKU can appear multiple times in the list.

---

## Improvements With More Time

- **PostgreSQL** with `pg_trgm` for efficient ILIKE search at scale
- **Computed column** for `stock_status` to enable DB-level filtering
- **Import history page** — list past uploads by `batch_id` with the ability to review or undo
- **Role-based access control** — view-only vs. edit vs. admin
- **GraphQL API** — useful for flexible querying from complex UIs
- **Frontend tests** — Vitest + React Testing Library for `StockBadge` and filter behavior
- **Optimistic UI updates** on import — show spinner inline without blocking the table

---

## Visualization Choice

**Stacked Bar Chart — Stock Status by Warehouse**

Implemented with Recharts `BarChart`. Each bar represents a warehouse, stacked with three segments: In Stock (green), Low Stock (yellow), Out of Stock (red).

**Why this chart:** A warehouse manager's primary concern is *which warehouses have stock health problems*. This view shows both the total item count per warehouse and the proportion of each status at a glance — more operationally actionable than a pie chart showing catalog distribution. The color coding matches the badge colors used in the table, creating visual consistency.
