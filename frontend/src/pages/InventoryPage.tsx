import { useState } from "react";
import {
  Button,
  Container,
  Group,
  Paper,
  Stack,
  Title,
} from "@mantine/core";
import { useDisclosure } from "@mantine/hooks";
import { IconUpload } from "@tabler/icons-react";
import { StockByWarehouseChart } from "../components/Charts/StockByWarehouse";
import { FilterBar } from "../components/InventoryTable/FilterBar";
import { InventoryTable } from "../components/InventoryTable";
import { ImportModal } from "../components/ImportModal";
import { useInventoryItems, useItemsMeta } from "../hooks/useInventory";
import type { ItemsQueryParams } from "../types/inventory";

const DEFAULT_FILTERS: ItemsQueryParams = {
  page: 1,
  page_size: 20,
  sort_by: "name",
  sort_order: "asc",
};

export function InventoryPage() {
  const [filters, setFilters] = useState<ItemsQueryParams>(DEFAULT_FILTERS);
  const [importOpened, { open: openImport, close: closeImport }] = useDisclosure(false);

  const { data, isLoading, isError } = useInventoryItems(filters);
  const { data: meta } = useItemsMeta();

  return (
    <Container size="xl" py="md">
      <Stack gap="lg">
        <Group justify="space-between" align="center">
          <Title order={2}>Inventory</Title>
          <Button leftSection={<IconUpload size={16} />} onClick={openImport}>
            Import CSV
          </Button>
        </Group>

        <StockByWarehouseChart />

        <Paper withBorder p="md" radius="sm">
          <FilterBar
            filters={filters}
            categories={meta?.categories || []}
            warehouses={meta?.warehouses || []}
            onChange={setFilters}
            onReset={() => setFilters(DEFAULT_FILTERS)}
          />
        </Paper>

        <InventoryTable
          items={data?.items || []}
          total={data?.total || 0}
          page={filters.page || 1}
          pageSize={filters.page_size || 20}
          totalPages={data?.total_pages || 1}
          isLoading={isLoading}
          isError={isError}
          onPageChange={(p) => setFilters((f) => ({ ...f, page: p }))}
        />
      </Stack>

      <ImportModal opened={importOpened} onClose={closeImport} />
    </Container>
  );
}
