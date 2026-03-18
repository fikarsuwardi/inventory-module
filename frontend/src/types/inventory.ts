export type StockStatus = "in_stock" | "low_stock" | "out_of_stock";

export interface InventoryItem {
  item_id: number;
  sku: string;
  name: string;
  category: string;
  warehouse: string;
  quantity_on_hand: number;
  reorder_threshold: number;
  last_updated: string;
  stock_status: StockStatus;
}

export interface PaginatedItemsResponse {
  items: InventoryItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ItemsMeta {
  categories: string[];
  warehouses: string[];
}

export interface RowError {
  row: number;
  sku: string | null;
  error: string;
}

export interface ImportSummary {
  total_rows: number;
  accepted: number;
  rejected: number;
}

export interface ImportResult {
  batch_id: string;
  summary: ImportSummary;
  errors: RowError[];
}

export interface WarehouseStockData {
  warehouse: string;
  in_stock: number;
  low_stock: number;
  out_of_stock: number;
}

export interface StockByWarehouseResponse {
  data: WarehouseStockData[];
}

export interface ItemsQueryParams {
  search?: string;
  category?: string;
  warehouse?: string;
  stock_status?: StockStatus;
  sort_by?: "name" | "quantity_on_hand" | "last_updated";
  sort_order?: "asc" | "desc";
  page?: number;
  page_size?: number;
}
