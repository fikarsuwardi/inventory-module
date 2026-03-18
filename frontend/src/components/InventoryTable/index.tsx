import { Alert, Center, Loader, Pagination, Paper, Table, Text } from "@mantine/core";
import { IconAlertCircle } from "@tabler/icons-react";
import type { InventoryItem } from "../../types/inventory";
import { StockBadge } from "./StockBadge";

interface Props {
  items: InventoryItem[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
  isLoading: boolean;
  isError: boolean;
  onPageChange: (page: number) => void;
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

export function InventoryTable({
  items,
  total,
  page,
  totalPages,
  isLoading,
  isError,
  onPageChange,
}: Props) {
  if (isLoading) {
    return (
      <Center h={200}>
        <Loader />
      </Center>
    );
  }

  if (isError) {
    return (
      <Alert icon={<IconAlertCircle size={16} />} color="red" title="Error">
        Failed to load inventory items. Check that the backend is running.
      </Alert>
    );
  }

  return (
    <Paper withBorder radius="sm">
      <Table striped highlightOnHover withTableBorder={false} verticalSpacing="sm">
        <Table.Thead>
          <Table.Tr>
            <Table.Th>SKU</Table.Th>
            <Table.Th>Name</Table.Th>
            <Table.Th>Category</Table.Th>
            <Table.Th>Warehouse</Table.Th>
            <Table.Th>Qty on Hand</Table.Th>
            <Table.Th>Reorder At</Table.Th>
            <Table.Th>Status</Table.Th>
            <Table.Th>Last Updated</Table.Th>
          </Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {items.length === 0 ? (
            <Table.Tr>
              <Table.Td colSpan={8}>
                <Center py="xl">
                  <Text c="dimmed">No items found</Text>
                </Center>
              </Table.Td>
            </Table.Tr>
          ) : (
            items.map((item) => (
              <Table.Tr key={item.item_id}>
                <Table.Td>
                  <Text size="sm" fw={500} c="blue.6">
                    {item.sku}
                  </Text>
                </Table.Td>
                <Table.Td>{item.name}</Table.Td>
                <Table.Td>{item.category}</Table.Td>
                <Table.Td>{item.warehouse}</Table.Td>
                <Table.Td fw={600}>{item.quantity_on_hand}</Table.Td>
                <Table.Td c="dimmed">{item.reorder_threshold}</Table.Td>
                <Table.Td>
                  <StockBadge status={item.stock_status} />
                </Table.Td>
                <Table.Td c="dimmed">{formatDate(item.last_updated)}</Table.Td>
              </Table.Tr>
            ))
          )}
        </Table.Tbody>
      </Table>

      {totalPages > 1 && (
        <Center py="md">
          <Pagination
            total={totalPages}
            value={page}
            onChange={onPageChange}
            size="sm"
          />
        </Center>
      )}

      <Text size="xs" c="dimmed" ta="right" px="md" pb="xs">
        {total} item{total !== 1 ? "s" : ""} total
      </Text>
    </Paper>
  );
}
