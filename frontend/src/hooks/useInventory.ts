import { useQuery } from "@tanstack/react-query";
import { getItems, getItemsMeta, getStockByWarehouse } from "../api/inventory";
import type { ItemsQueryParams } from "../types/inventory";

export function useInventoryItems(params: ItemsQueryParams) {
  return useQuery({
    queryKey: ["inventory-items", params],
    queryFn: () => getItems(params),
    placeholderData: (prev) => prev,
  });
}

export function useItemsMeta() {
  return useQuery({
    queryKey: ["items-meta"],
    queryFn: getItemsMeta,
    staleTime: 5 * 60 * 1000, // 5 min — categories/warehouses rarely change
  });
}

export function useStockByWarehouse() {
  return useQuery({
    queryKey: ["stock-by-warehouse"],
    queryFn: getStockByWarehouse,
  });
}
