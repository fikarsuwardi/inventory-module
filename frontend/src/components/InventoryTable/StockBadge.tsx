import { Badge } from "@mantine/core";
import type { StockStatus } from "../../types/inventory";

interface Props {
  status: StockStatus;
}

const CONFIG: Record<StockStatus, { label: string; color: string }> = {
  in_stock: { label: "In Stock", color: "green" },
  low_stock: { label: "Low Stock", color: "yellow" },
  out_of_stock: { label: "Out of Stock", color: "red" },
};

export function StockBadge({ status }: Props) {
  const { label, color } = CONFIG[status];
  return (
    <Badge color={color} variant="light" radius="sm">
      {label}
    </Badge>
  );
}
