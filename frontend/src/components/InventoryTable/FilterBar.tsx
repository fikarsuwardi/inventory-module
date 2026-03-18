import {
  Button,
  Group,
  Select,
  Stack,
  TextInput,
} from "@mantine/core";
import { IconSearch, IconX } from "@tabler/icons-react";
import type { ItemsQueryParams, StockStatus } from "../../types/inventory";

interface Props {
  filters: ItemsQueryParams;
  categories: string[];
  warehouses: string[];
  onChange: (filters: ItemsQueryParams) => void;
  onReset: () => void;
}

const STOCK_STATUS_OPTIONS = [
  { value: "in_stock", label: "In Stock" },
  { value: "low_stock", label: "Low Stock" },
  { value: "out_of_stock", label: "Out of Stock" },
];

const SORT_BY_OPTIONS = [
  { value: "name", label: "Name" },
  { value: "quantity_on_hand", label: "Quantity" },
  { value: "last_updated", label: "Last Updated" },
];

export function FilterBar({ filters, categories, warehouses, onChange, onReset }: Props) {
  const update = (patch: Partial<ItemsQueryParams>) =>
    onChange({ ...filters, ...patch, page: 1 });

  return (
    <Stack gap="sm">
      <Group grow wrap="wrap">
        <TextInput
          placeholder="Search by name or SKU..."
          leftSection={<IconSearch size={16} />}
          value={filters.search || ""}
          onChange={(e) => update({ search: e.currentTarget.value || undefined })}
        />
        <Select
          placeholder="All Categories"
          clearable
          data={categories}
          value={filters.category || null}
          onChange={(v) => update({ category: v || undefined })}
        />
        <Select
          placeholder="All Warehouses"
          clearable
          data={warehouses}
          value={filters.warehouse || null}
          onChange={(v) => update({ warehouse: v || undefined })}
        />
        <Select
          placeholder="All Statuses"
          clearable
          data={STOCK_STATUS_OPTIONS}
          value={filters.stock_status || null}
          onChange={(v) => update({ stock_status: (v as StockStatus) || undefined })}
        />
      </Group>
      <Group justify="space-between">
        <Group gap="xs">
          <Select
            label="Sort by"
            size="xs"
            data={SORT_BY_OPTIONS}
            value={filters.sort_by || "name"}
            onChange={(v) =>
              update({
                sort_by: (v as ItemsQueryParams["sort_by"]) || "name",
              })
            }
            w={160}
          />
          <Select
            label="Order"
            size="xs"
            data={[
              { value: "asc", label: "Ascending" },
              { value: "desc", label: "Descending" },
            ]}
            value={filters.sort_order || "asc"}
            onChange={(v) =>
              update({ sort_order: (v as "asc" | "desc") || "asc" })
            }
            w={130}
          />
        </Group>
        <Button
          variant="subtle"
          color="gray"
          size="xs"
          leftSection={<IconX size={14} />}
          onClick={onReset}
          mt="auto"
        >
          Reset filters
        </Button>
      </Group>
    </Stack>
  );
}
