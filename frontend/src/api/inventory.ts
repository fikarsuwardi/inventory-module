import client from "./client";
import type {
  ImportResult,
  ItemsMeta,
  ItemsQueryParams,
  PaginatedItemsResponse,
  StockByWarehouseResponse,
} from "../types/inventory";

export async function getItems(
  params: ItemsQueryParams
): Promise<PaginatedItemsResponse> {
  const { data } = await client.get<PaginatedItemsResponse>("/api/v1/items", {
    params,
  });
  return data;
}

export async function getItemsMeta(): Promise<ItemsMeta> {
  const { data } = await client.get<ItemsMeta>("/api/v1/items/meta");
  return data;
}

export async function getStockByWarehouse(): Promise<StockByWarehouseResponse> {
  const { data } = await client.get<StockByWarehouseResponse>(
    "/api/v1/analytics/stock-by-warehouse"
  );
  return data;
}

export async function importCsv(file: File): Promise<ImportResult> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await client.post<ImportResult>(
    "/api/v1/import/csv",
    formData,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return data;
}
