import { Center, Loader, Paper, Text, Title } from "@mantine/core";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useStockByWarehouse } from "../../hooks/useInventory";

export function StockByWarehouseChart() {
  const { data, isLoading, isError } = useStockByWarehouse();

  return (
    <Paper withBorder p="md" radius="sm">
      <Title order={5} mb="md">
        Stock Status by Warehouse
      </Title>

      {isLoading && (
        <Center h={200}>
          <Loader size="sm" />
        </Center>
      )}

      {isError && (
        <Center h={200}>
          <Text c="dimmed" size="sm">
            Unable to load chart data
          </Text>
        </Center>
      )}

      {data && data.data.length > 0 && (
        <ResponsiveContainer width="100%" height={220}>
          <BarChart
            data={data.data}
            margin={{ top: 4, right: 16, left: 0, bottom: 4 }}
          >
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="warehouse" tick={{ fontSize: 12 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar dataKey="in_stock" name="In Stock" stackId="a" fill="#40c057" />
            <Bar dataKey="low_stock" name="Low Stock" stackId="a" fill="#fab005" />
            <Bar
              dataKey="out_of_stock"
              name="Out of Stock"
              stackId="a"
              fill="#fa5252"
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      )}

      {data && data.data.length === 0 && (
        <Center h={200}>
          <Text c="dimmed" size="sm">
            No data available
          </Text>
        </Center>
      )}
    </Paper>
  );
}
