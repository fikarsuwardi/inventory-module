import {
  Alert,
  Badge,
  Group,
  ScrollArea,
  Stack,
  Table,
  Text,
  Title,
} from "@mantine/core";
import { IconCheck, IconX } from "@tabler/icons-react";
import type { ImportResult } from "../../types/inventory";

interface Props {
  result: ImportResult;
}

export function ImportResultView({ result }: Props) {
  const { summary, errors } = result;
  const allGood = summary.rejected === 0;

  return (
    <Stack gap="md">
      <Group gap="xs">
        {allGood ? (
          <Alert icon={<IconCheck size={16} />} color="green" title="Import Successful" w="100%">
            All {summary.accepted} rows were accepted and applied.
          </Alert>
        ) : (
          <Alert icon={<IconX size={16} />} color="orange" title="Partial Import" w="100%">
            {summary.accepted} of {summary.total_rows} rows accepted.{" "}
            {summary.rejected} rejected.
          </Alert>
        )}
      </Group>

      <Group gap="lg">
        <Stack gap={2} align="center">
          <Text fw={700} size="xl">{summary.total_rows}</Text>
          <Text size="xs" c="dimmed">Total Rows</Text>
        </Stack>
        <Stack gap={2} align="center">
          <Text fw={700} size="xl" c="green">{summary.accepted}</Text>
          <Text size="xs" c="dimmed">Accepted</Text>
        </Stack>
        <Stack gap={2} align="center">
          <Text fw={700} size="xl" c="red">{summary.rejected}</Text>
          <Text size="xs" c="dimmed">Rejected</Text>
        </Stack>
      </Group>

      {errors.length > 0 && (
        <>
          <Title order={6}>Validation Errors</Title>
          <ScrollArea h={200}>
            <Table striped withTableBorder withColumnBorders fz="xs">
              <Table.Thead>
                <Table.Tr>
                  <Table.Th w={60}>Row</Table.Th>
                  <Table.Th w={120}>SKU</Table.Th>
                  <Table.Th>Error</Table.Th>
                </Table.Tr>
              </Table.Thead>
              <Table.Tbody>
                {errors.map((err, i) => (
                  <Table.Tr key={i}>
                    <Table.Td>
                      {err.row > 0 ? (
                        <Badge size="xs" variant="outline" color="red">
                          #{err.row}
                        </Badge>
                      ) : (
                        <Badge size="xs" variant="outline" color="orange">
                          batch
                        </Badge>
                      )}
                    </Table.Td>
                    <Table.Td c="dimmed">{err.sku || "—"}</Table.Td>
                    <Table.Td c="red.7">{err.error}</Table.Td>
                  </Table.Tr>
                ))}
              </Table.Tbody>
            </Table>
          </ScrollArea>
        </>
      )}
    </Stack>
  );
}
